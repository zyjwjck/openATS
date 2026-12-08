# Create your views here.
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Communication, Jd, User
from ats.serializers import CommunicationSerializer


def _resolve_hr(request):
    """从 TOKEN 请求头解析当前企业/HR；求职者或管理员返回 None。"""
    token = request.META.get('HTTP_TOKEN', '')
    if not token:
        return None
    return User.objects.filter(token=token, role='2').first()


def _ensure_hr_owns_jd(jd_id, hr):
    """HR 只能访问归属自己的岗位，避免消息串到其它 HR。"""
    if hr is None:
        return True
    if not jd_id:
        return False
    return Jd.objects.filter(pk=jd_id, user=hr).exists()


@api_view(['GET'])
def list_api(request):
    """求职者视角：某岗位下，当前求职者与 HR 的对话历史"""
    userId = request.GET.get("userId", None)
    jdId = request.GET.get("jdId", None)
    companyId = request.GET.get("companyId", None)
    if not (userId and jdId and companyId):
        return APIResponse(code=1, msg='参数不能为空')
    if not _ensure_hr_owns_jd(jdId, _resolve_hr(request)):
        return APIResponse(code=1, msg='无权查看该岗位的沟通记录')
    communications = Communication.objects.select_related("user", "jd", "company").filter(
        user=userId, jd=jdId, company=companyId).order_by('create_time')
    serializer = CommunicationSerializer(communications, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def list_by_company(request):
    """HR 视角：仅返回归属当前 HR 的岗位收到的沟通消息（前端按 岗位+求职者 分组）。

    消息随岗位归属走：后台调整岗位归属 HR 后，该岗位的历史消息自动同步到新 HR，
    其它同公司 HR 看不到这些消息。"""
    hr = _resolve_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='未获取到当前HR身份')
    communications = Communication.objects.select_related("user", "jd", "company").filter(
        jd__user=hr).order_by('create_time')
    serializer = CommunicationSerializer(communications, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def list_by_user(request):
    """求职者视角：当前求职者发起过的所有沟通记录（前端按 公司+岗位 分组）"""
    userId = request.GET.get("userId", None)
    if not userId:
        return APIResponse(code=1, msg='userId不能为空')
    communications = Communication.objects.select_related("user", "jd", "jd__classification", "company").filter(
        user=userId).order_by('create_time')
    serializer = CommunicationSerializer(communications, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def create(request):
    if not _ensure_hr_owns_jd(request.data.get('jd'), _resolve_hr(request)):
        return APIResponse(code=1, msg='无权向该岗位发送消息')
    serializer = CommunicationSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='发送成功', data=serializer.data)
    else:
        print(serializer.errors)

    return APIResponse(code=1, msg='发送失败')