from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Label
from ats.serializers import LabelSerializer


def _apply_filters(queryset, request):
    """叠加 type / parent / keyword 过滤条件并按创建时间倒序。"""
    label_type = request.GET.get('type')
    if label_type:
        queryset = queryset.filter(type=label_type)

    parent = request.GET.get('parent')
    if parent == 'none':
        queryset = queryset.filter(parent__isnull=True)
    elif parent:
        queryset = queryset.filter(parent_id=parent)

    keyword = request.GET.get('keyword')
    if keyword:
        queryset = queryset.filter(title__contains=keyword)

    return queryset.order_by('-create_time')


@api_view(['GET'])
def list_api(request):
    labels = _apply_filters(Label.objects.all(), request)
    return APIResponse(code=0, msg='查询成功', data=LabelSerializer(labels, many=True).data)


@api_view(['POST'])
def create(request):
    data = request.data
    if not data.get('type'):
        data = data.copy()
        data['type'] = 'label'
    serializer = LabelSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        label = Label.objects.get(pk=pk)
    except Label.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = LabelSerializer(label, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Label.objects.filter(id__in=ids_arr).delete()
    except Label.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')