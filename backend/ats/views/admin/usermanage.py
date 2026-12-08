from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import User
from ats.privacy import record_privacy_consent
from ats.serializers import UserSerializer
from ats.utils import md5value


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get("keyword", None)
    status = request.GET.get("status", None)
    users = User.objects.all()
    if keyword:
        users = users.filter(username__contains=keyword)
    if status:
        users = users.filter(status=status)
    users = users.order_by('-create_time')
    serializer = UserSerializer(users, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def info(request):
    pk = request.GET.get('id', -1)
    try:
        user = User.objects.get(pk=pk)
        serializer = UserSerializer(user)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')


@api_view(['POST'])
def create(request):
    data = request.data.copy()
    if 'password' in data:
        data['password'] = md5value(data['password'])
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        record_privacy_consent(user, 'user', 'admin_create', request, agreed=False)
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    data = request.data.copy()
    # username 可编辑，不再强制删除
    if 'password' in data and data['password']:
        data['password'] = md5value(data['password'])

    serializer = UserSerializer(user, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def updatePwd(request):
    pk = request.GET.get('id', -1)
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    password = request.data.get('password', None)
    newPassword1 = request.data.get('newPassword1', None)
    newPassword2 = request.data.get('newPassword2', None)

    if not password or not newPassword1 or not newPassword2:
        return APIResponse(code=1, msg='不能为空')

    if user.password != md5value(password):
        return APIResponse(code=1, msg='原密码不正确')

    if newPassword1 != newPassword2:
        return APIResponse(code=1, msg='两次密码不一致')

    user.password = md5value(newPassword1)
    user.save()
    return APIResponse(code=0, msg='更新成功')


@api_view(['POST'])
def admin_reset_pwd(request):
    """管理员在后台重置指定用户密码，无需原密码。"""
    pk = request.GET.get('id', -1)
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    new_password = request.data.get('newPassword1', None)
    confirm_password = request.data.get('newPassword2', None)
    if not new_password or not confirm_password:
        return APIResponse(code=1, msg='密码不能为空')
    if new_password != confirm_password:
        return APIResponse(code=1, msg='两次密码不一致')

    user.password = md5value(new_password)
    user.save()
    return APIResponse(code=0, msg='密码重置成功')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        User.objects.filter(id__in=ids_arr).delete()
    except User.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')


@api_view(['POST'])
def admin_login(request):
    username = request.data['username']
    password = md5value(request.data['password'])

    users = User.objects.filter(username=username, password=password)
    if len(users) > 0:
        user = users[0]

        if user.role not in ['1', '3']:
            return APIResponse(code=1, msg='该帐号不是后台管理员帐号')

        data = {
            'admin_token': md5value(username + 'admin')
        }
        serializer = UserSerializer(user, data=data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse(code=0, msg='登录成功', data=serializer.data)

    return APIResponse(code=1, msg='用户名或密码错误')
