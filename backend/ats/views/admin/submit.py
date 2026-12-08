from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Submit
from ats.serializers import SubmitSerializer


def _ordered_submits(request):
    """按关键词（id 模糊匹配）筛选并按创建时间倒序。"""
    keyword = request.GET.get("keyword", None)
    if keyword:
        return Submit.objects.filter(id__contains=keyword).order_by('-create_time')
    return Submit.objects.all().order_by('-create_time')


@api_view(['GET'])
def list_api(request):
    submits = _ordered_submits(request)
    return APIResponse(code=0, msg='查询成功', data=SubmitSerializer(submits, many=True).data)


@api_view(['GET'])
def detail(request):
    pk = request.GET.get('id', -1)
    try:
        submit = Submit.objects.get(pk=pk)
        return APIResponse(code=0, msg='查询成功', data=SubmitSerializer(submit).data)
    except Submit.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')


def _apply_serializer(serializer, success_msg):
    """校验通过后统一返回保存成功响应，失败时返回参数错误。"""
    if serializer.is_valid():
        instance = serializer.save()
        return APIResponse(code=0, msg=success_msg, data=SubmitSerializer(instance).data)
    return APIResponse(code=1, msg='保存失败')


@api_view(['POST'])
def create(request):
    return _apply_serializer(SubmitSerializer(data=request.data), '创建成功')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', '')
    if not pk.isdigit():
        return APIResponse(code=1, msg='参数错误')
    submit = Submit.objects.filter(pk=pk).first()
    if submit is None:
        return APIResponse(code=1, msg='对象不存在')
    return _apply_serializer(SubmitSerializer(submit, data=request.data), '更新成功')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Submit.objects.filter(id__in=ids_arr).delete()
    except Submit.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')