from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Haibao
from ats.serializers import HaibaoSerializer


def _wrap_saved(serializer):
    """校验通过后统一封装保存成功响应，失败时返回参数错误。"""
    if serializer.is_valid():
        instance = serializer.save()
        return APIResponse(code=0, msg='保存成功', data=HaibaoSerializer(instance).data)
    return APIResponse(code=1, msg='保存失败')


@api_view(['GET'])
def list_api(request):
    haibaos = Haibao.objects.order_by('-create_time')
    payload = HaibaoSerializer(haibaos, many=True).data
    return APIResponse(code=0, msg='查询成功', data=payload)


@api_view(['POST'])
def create(request):
    return _wrap_saved(HaibaoSerializer(data=request.data))


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', '')
    if not pk.isdigit():
        return APIResponse(code=1, msg='参数错误')
    haibao = Haibao.objects.filter(pk=pk).first()
    if haibao is None:
        return APIResponse(code=1, msg='对象不存在')
    return _wrap_saved(HaibaoSerializer(haibao, data=request.data))


@api_view(['POST'])
def delete(request):
    raw = request.GET.get('ids', '')
    id_list = [item.strip() for item in raw.split(',') if item.strip().isdigit()]
    if not id_list:
        return APIResponse(code=1, msg='参数错误')
    removed = Haibao.objects.filter(id__in=id_list).delete()[0]
    if not removed:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')