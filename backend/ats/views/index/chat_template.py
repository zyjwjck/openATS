from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import ChatTemplate
from ats.serializers import ChatTemplateSerializer


@api_view(['GET'])
def list_api(request):
    """按登录用户 + 角色查询话术模板"""
    user = request.GET.get('user', None)
    role = request.GET.get('role', 'hr')
    if user is None:
        return APIResponse(code=1, msg='user不能为空')
    qs = ChatTemplate.objects.filter(user=user, role=role).order_by('-create_time')
    serializer = ChatTemplateSerializer(qs, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def create(request):
    data = request.data.copy()
    content = (data.get('content') or '').strip()
    if not content:
        return APIResponse(code=1, msg='话术内容不能为空')
    data['content'] = content
    serializer = ChatTemplateSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败', data=serializer.errors)


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        item = ChatTemplate.objects.get(pk=pk)
    except ChatTemplate.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    data = request.data.copy()
    if 'content' in data:
        content = (data.get('content') or '').strip()
        if not content:
            return APIResponse(code=1, msg='话术内容不能为空')
        data['content'] = content
    serializer = ChatTemplateSerializer(item, data=data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败', data=serializer.errors)


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    if not ids:
        return APIResponse(code=1, msg='ids不能为空')
    ChatTemplate.objects.filter(id__in=[x for x in ids.split(',') if x]).delete()
    return APIResponse(code=0, msg='删除成功')
