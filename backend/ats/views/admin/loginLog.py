from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import LoginLog
from ats.serializers import LoginLogSerializer


def _filtered_logs(request):
    """按用户名关键词筛选登录日志，按日志时间倒序返回。"""
    keyword = request.GET.get("keyword", None)
    if keyword:
        return LoginLog.objects.filter(username__contains=keyword).order_by('-log_time')
    return LoginLog.objects.all().order_by('-log_time')


def _apply_serializer(serializer, success_msg):
    """校验通过后统一返回保存成功响应，失败时返回参数错误。"""
    if serializer.is_valid():
        instance = serializer.save()
        return APIResponse(code=0, msg=success_msg, data=LoginLogSerializer(instance).data)
    return APIResponse(code=1, msg='保存失败')


@api_view(['GET'])
def list_api(request):
    logs = _filtered_logs(request)
    payload = LoginLogSerializer(logs, many=True).data
    return APIResponse(code=0, msg='查询成功', data=payload)


@api_view(['POST'])
def create(request):
    return _apply_serializer(LoginLogSerializer(data=request.data), '创建成功')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', '')
    if not pk.isdigit():
        return APIResponse(code=1, msg='参数错误')
    log = LoginLog.objects.filter(pk=pk).first()
    if log is None:
        return APIResponse(code=1, msg='对象不存在')
    return _apply_serializer(LoginLogSerializer(log, data=request.data), '更新成功')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        LoginLog.objects.filter(id__in=ids_arr).delete()
    except LoginLog.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')