from rest_framework.decorators import api_view, authentication_classes

from ats import utils
from ats.auth.token_auth import TokenAuthentication
from ats.handler import APIResponse
from ats.models import JobSeeker, User
from ats.privacy import DEFAULT_PRIVACY_VERSION, is_agreed, record_privacy_consent
from ats.serializers import JobSeekerSerializer, LoginLogSerializer, UserSerializer
from ats.utils import md5value

_IDENTITY_MODELS = (('jobseeker', JobSeeker), ('user', User))


def _locate_identity(request):
    """按请求 token 或 id 定位当前登录者，返回 (身份标识, 实例)。"""
    token = request.META.get('HTTP_TOKEN', '')
    if token:
        for label, model in _IDENTITY_MODELS:
            instance = model.objects.filter(token=token).first()
            if instance:
                return label, instance

    pk = request.query_params.get('id', -1)
    for label, model in _IDENTITY_MODELS:
        instance = model.objects.filter(pk=pk).first()
        if instance:
            return label, instance
    return None, None


def _persist_login_log(request):
    """尽力记录一次登录日志，写日志失败不影响主流程。"""
    try:
        serializer = LoginLogSerializer(data={
            'username': request.data['username'],
            'ip': utils.get_ip(request),
            'ua': utils.get_ua(request),
            'privacy_agreed': is_agreed(request.data.get('privacy_agreed')),
        })
        if serializer.is_valid():
            serializer.save()
        else:
            print(serializer.errors)
    except Exception as exc:
        print(exc)


def _grant_jobseeker(seeker):
    """求职者登录后刷新令牌并返回序列化数据。"""
    seeker.token = md5value(seeker.username)
    seeker.save()
    payload = dict(JobSeekerSerializer(seeker).data)
    payload.update(role='2', jd_role='0')
    return payload


@api_view(['POST'])
def login(request):
    payload = request.data
    username = payload.get('username', '')
    password = md5value(payload.get('password', ''))

    seekers = JobSeeker.objects.filter(username=username, password=password)
    if seekers.exists():
        seeker = seekers.first()
        _persist_login_log(request)
        record_privacy_consent(
            seeker, 'jobseeker', 'login', request,
            agreed=request.data.get('privacy_agreed'),
            version=request.data.get('privacy_version'),
        )
        return APIResponse(code=0, msg='登录成功', data=_grant_jobseeker(seeker))

    users = User.objects.filter(username=username, password=password)
    if users.exists():
        user = users.first()
        if user.role in ('1', '3'):
            return APIResponse(code=1, msg='该帐号为后台管理员帐号')
        data = {
            'username': username,
            'password': password,
            'token': md5value(username),
        }
        serializer = UserSerializer(user, data=data)
        if not serializer.is_valid():
            print(serializer.errors)
        else:
            serializer.save()
            _persist_login_log(request)
            record_privacy_consent(
                user, 'user', 'login', request,
                agreed=payload.get('privacy_agreed'),
                version=payload.get('privacy_version'),
            )
            return APIResponse(code=0, msg='登录成功', data=serializer.data)

    return APIResponse(code=1, msg='用户名或密码错误')


@api_view(['POST'])
def register(request):
    username = request.data.get('username')
    password = request.data.get('password')
    confirm = request.data.get('repassword')
    if not username or not password or not confirm:
        return APIResponse(code=1, msg='用户名或密码不能为空')
    if password != confirm:
        return APIResponse(code=1, msg='密码不一致')
    if not is_agreed(request.data.get('privacy_agreed')):
        return APIResponse(code=1, msg='请先阅读并同意隐私协议')
    privacy_version = request.data.get('privacy_version') or DEFAULT_PRIVACY_VERSION

    jd_role = request.data.get('jd_role', '0')
    if jd_role not in ('0', '1'):
        jd_role = '0'

    if jd_role == '0':
        if JobSeeker.objects.filter(username=username).exists():
            return APIResponse(code=1, msg='该用户名已存在')
        serializer = JobSeekerSerializer(data={
            'username': username,
            'password': md5value(password),
            'status': '0',
        })
        if serializer.is_valid():
            seeker = serializer.save()
            record_privacy_consent(
                seeker, 'jobseeker', 'register', request,
                agreed=True, version=privacy_version,
            )
            return APIResponse(code=0, msg='创建成功', data=serializer.data)
        print(serializer.errors)
        return APIResponse(code=1, msg='创建失败')

    if User.objects.filter(username=username).exists():
        return APIResponse(code=1, msg='该用户名已存在')
    serializer = UserSerializer(data={
        'username': username,
        'password': md5value(password),
        'role': 2,
        'status': '0',
        'jd_role': jd_role,
    })
    if serializer.is_valid():
        user = serializer.save()
        record_privacy_consent(
            user, 'user', 'register', request,
            agreed=True, version=privacy_version,
        )
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    print(serializer.errors)
    return APIResponse(code=1, msg='创建失败')


@api_view(['GET'])
def info(request):
    label, instance = _locate_identity(request)
    if instance is None:
        return APIResponse(code=1, msg='对象不存在')
    serializer = JobSeekerSerializer(instance) if label == 'jobseeker' else UserSerializer(instance)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
def update(request):
    label, instance = _locate_identity(request)
    if instance is None:
        return APIResponse(code=1, msg='对象不存在')

    clear_avatar = str(request.data.get('clear_avatar') or '').lower() in ('1', 'true')
    data = request.data.copy()
    for field in ('username', 'password', 'role', 'clear_avatar'):
        data.pop(field, None)
    serializer = JobSeekerSerializer(instance, data=data) if label == 'jobseeker' else UserSerializer(instance, data=data)
    if serializer.is_valid():
        obj = serializer.save()
        if clear_avatar:
            obj.avatar = None
            obj.save(update_fields=['avatar'])
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    print(serializer.errors)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
def updatePwd(request):
    _, instance = _locate_identity(request)
    if instance is None:
        return APIResponse(code=1, msg='对象不存在！')

    old_password = request.data.get('password')
    new_password = request.data.get('newPassword1')
    confirm_password = request.data.get('newPassword2')
    if not old_password or not new_password or not confirm_password:
        return APIResponse(code=1, msg='不能为空！')
    if instance.password != md5value(old_password):
        return APIResponse(code=1, msg='原密码不正确！')
    if new_password != confirm_password:
        return APIResponse(code=1, msg='两次密码不一致！')

    instance.password = md5value(new_password)
    instance.save()
    return APIResponse(code=0, msg='更新成功')