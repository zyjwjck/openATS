from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import ErrorLog
from ats.serializers import ErrorLogSerializer


@api_view(['GET'])
def list_api(request):
    """分页查询错误日志，按日志时间倒序返回。"""
    logs = ErrorLog.objects.all().order_by('-log_time')
    payload = ErrorLogSerializer(logs, many=True).data
    return APIResponse(code=0, msg='查询成功', data=payload)