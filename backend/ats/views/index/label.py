from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Label
from ats.serializers import LabelSerializer


@api_view(['GET'])
def list_api(request):
    """前台标签列表，支持按 type 过滤，按创建时间倒序返回。"""
    label_type = request.query_params.get('type')
    queryset = Label.objects.all().order_by('-create_time')
    if label_type:
        queryset = queryset.filter(type=label_type)
    return APIResponse(code=0, msg='查询成功', data=LabelSerializer(queryset, many=True).data)
