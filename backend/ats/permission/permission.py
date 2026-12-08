"""演示管理员判定。

旧项目直接读请求头并查询用户；这里将请求头提取、账号查询和角色判定
拆成三个独立步骤，便于复用和测试。
"""
from ats.models import User

DEMO_HEADER = 'HTTP_ADMINTOKEN'
DEMO_ROLE_CODE = '3'


def _extract_demo_token(request):
    return request.META.get(DEMO_HEADER)


def _find_demo_account(token):
    if not token:
        return None
    return User.objects.filter(admin_token=token).first()


def _is_demo_role(account):
    return account is not None and account.role == DEMO_ROLE_CODE


def isDemoAdminUser(request):
    """判断当前请求是否来自演示管理员。"""
    token = _extract_demo_token(request)
    account = _find_demo_account(token)
    return _is_demo_role(account)