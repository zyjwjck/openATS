"""前台岗位分类查询接口"""
from rest_framework.decorators import api_view

from ats.models import Classification
from ats.serializers import ClassificationSerializer
from ats.views.list_kit import list_response


@api_view(['GET'])
def list_api(request):
    """按创建时间倒序返回全部分类"""
    queryset = Classification.objects.order_by('-create_time')
    return list_response(request, queryset, ClassificationSerializer)