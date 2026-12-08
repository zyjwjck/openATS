"""工具函数聚合包。

对外重新导出各子模块的函数，兼容既有的
`from ats import utils` 与 `from ats.utils import md5value` 两种写法。
"""
from ats.models import JobSeeker, User
from ats.serializers import ErrorLogSerializer

from .crypto_tools import md5value, dict_fetchall
from .request_tools import get_ip, get_ua
from .time_tools import get_timestamp, getWeekDays, get_monday


def resolve_request_context(request):
    """从请求头解析操作用户与来源页面，供操作/错误日志共用。

    每个请求只解析一次并缓存到 request 上，避免中间件与错误日志重复查库。
    """
    cached = getattr(request, '_log_context', None)
    if cached is not None:
        return cached

    username = ''
    role = ''
    admin_token = request.META.get('HTTP_ADMINTOKEN', '')
    if admin_token:
        admin = User.objects.filter(admin_token=admin_token).first()
        if admin:
            username = admin.username or ''
            role = '管理员'
    if not username:
        token = request.META.get('HTTP_TOKEN', '')
        if token:
            user = User.objects.filter(token=token).first()
            if user:
                username = user.username or ''
                role = '企业HR' if str(user.jd_role) == '1' else '企业用户'
            else:
                seeker = JobSeeker.objects.filter(token=token).first()
                if seeker:
                    username = seeker.username or ''
                    role = '求职者'

    context = {
        'username': username,
        'role': role,
        'page': request.META.get('HTTP_PAGE', '') or '',
    }
    request._log_context = context
    return context


def log_error(request, content):
    """把错误上下文写入错误日志表"""
    context = resolve_request_context(request)
    record = {
        'ip': get_ip(request),
        'method': request.method,
        'url': request.path,
        'content': content,
        **context,
    }
    serializer = ErrorLogSerializer(data=record)
    if serializer.is_valid():
        serializer.save()
