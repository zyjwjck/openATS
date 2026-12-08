"""请求上下文提取工具。"""


def get_ip(request):
    """提取请求来源 IP，优先取代理头"""
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def get_ua(request):
    """提取请求 User-Agent，截断到 200 字符"""
    agent = request.META.get('HTTP_USER_AGENT') or ''
    return agent[:200]
