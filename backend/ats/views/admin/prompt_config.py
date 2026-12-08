from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import PromptConfig
from ats.serializers import PromptConfigSerializer


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get('keyword')
    dimension = request.GET.get('dimension')
    scene = request.GET.get('scene')
    qs = PromptConfig.objects.all()
    if keyword:
        qs = qs.filter(name__contains=keyword)
    if dimension:
        qs = qs.filter(dimension=dimension)
    if scene:
        qs = qs.filter(scene=scene)
    serializer = PromptConfigSerializer(qs, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def detail(request):
    pk = request.GET.get('id', -1)
    try:
        item = PromptConfig.objects.get(pk=pk)
    except PromptConfig.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='查询成功', data=PromptConfigSerializer(item).data)


@api_view(['POST'])
def create(request):
    serializer = PromptConfigSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败', data=serializer.errors)


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        item = PromptConfig.objects.get(pk=pk)
    except PromptConfig.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    serializer = PromptConfigSerializer(item, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败', data=serializer.errors)


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    if not ids:
        return APIResponse(code=1, msg='ids不能为空')
    PromptConfig.objects.filter(id__in=[x for x in ids.split(',') if x]).delete()
    return APIResponse(code=0, msg='删除成功')
