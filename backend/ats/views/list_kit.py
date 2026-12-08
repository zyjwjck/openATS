"""只读列表接口的通用响应助手。"""
from ats.handler import APIResponse


def list_response(request, queryset, serializer_class, keyword_field=None):
    """按可选 keyword 过滤并序列化列表，保持统一响应结构。"""
    keyword = request.GET.get('keyword')
    if keyword and keyword_field:
        queryset = queryset.filter(**{f'{keyword_field}__contains': keyword})
    serializer = serializer_class(queryset, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)
