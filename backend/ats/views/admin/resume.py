from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Resume
from ats.serializers import ResumeSerializer

import json

EXPERIENCE_FIELDS = ['educations', 'works', 'projects']


def _coerce_json_fields(data):
    """前端/后台以 JSON 字符串提交经历数组（multipart 无法传数组），此处解析为列表后交给序列化器。
    统一转成普通 dict，避免 QueryDict 的列表包裹干扰 DRF JSONField 校验。"""
    if hasattr(data, 'getlist'):  # QueryDict / MultiValueDict
        d = {}
        for k in data.keys():
            lst = data.getlist(k)
            d[k] = lst[0] if len(lst) == 1 else lst
    else:
        d = dict(data)
    for f in EXPERIENCE_FIELDS:
        v = d.get(f)
        if isinstance(v, str):
            try:
                d[f] = json.loads(v)
            except (ValueError, TypeError):
                d[f] = []
    return d


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get("keyword", None)
    if keyword:
        resumes = Resume.objects.filter(name__contains=keyword).order_by('-id')
    else:
        resumes = Resume.objects.all().order_by('-id')
    serializer = ResumeSerializer(resumes, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def detail(request):
    pk = request.GET.get('id', -1)
    try:
        resume = Resume.objects.get(pk=pk)
        serializer = ResumeSerializer(resume)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    except Resume.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')


@api_view(['POST'])
def create(request):
    serializer = ResumeSerializer(data=_coerce_json_fields(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        resume = Resume.objects.get(pk=pk)
    except Resume.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = ResumeSerializer(resume, data=_coerce_json_fields(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Resume.objects.filter(id__in=ids_arr).delete()
    except Resume.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')
