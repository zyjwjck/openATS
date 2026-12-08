from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import OpLog
from ats.serializers import OpLogSerializer


@api_view(['GET'])
def list_api(request):
    """操作日志查询：按操作时间倒序返回全部记录，供后台审计页展示。"""
    logs = OpLog.objects.order_by('-re_time')
    payload = OpLogSerializer(logs, many=True).data
    return APIResponse(code=0, msg='查询成功', data=payload)