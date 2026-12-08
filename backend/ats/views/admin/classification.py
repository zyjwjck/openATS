from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Classification
from ats.serializers import ClassificationSerializer
from ats.views.list_kit import list_response


@api_view(['GET'])
def list_api(request):
    queryset = Classification.objects.all().order_by('-create_time')
    return list_response(request, queryset, ClassificationSerializer, keyword_field='title')


def _apply_serializer(serializer, success_msg):
    """校验通过后统一返回保存成功响应，失败时返回参数错误。"""
    if serializer.is_valid():
        instance = serializer.save()
        return APIResponse(code=0, msg=success_msg, data=ClassificationSerializer(instance).data)
    return APIResponse(code=1, msg='保存失败')


@api_view(['POST'])
def create(request):
    return _apply_serializer(ClassificationSerializer(data=request.data), '创建成功')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', '')
    if not pk.isdigit():
        return APIResponse(code=1, msg='参数错误')
    classification = Classification.objects.filter(pk=pk).first()
    if classification is None:
        return APIResponse(code=1, msg='对象不存在')
    return _apply_serializer(ClassificationSerializer(classification, data=request.data), '更新成功')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Classification.objects.filter(id__in=ids_arr).delete()
    except Classification.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')
