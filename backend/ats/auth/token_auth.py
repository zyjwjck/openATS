"""DRF 令牌认证：区分后台管理员令牌与前台用户令牌。"""
from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication

from ats.models import JobSeeker, User

ADMIN_TOKEN_HEADER = 'HTTP_ADMINTOKEN'
FRONT_TOKEN_HEADER = 'HTTP_TOKEN'
END_USER_ROLE = '2'
PRIVILEGED_ROLES = ('1', '3')
ADMIN_FAILURE = 'AUTH_FAIL_END'
FRONT_FAILURE = 'AUTH_FAIL_FRONT'


def _header_value(request, header_name, default=''):
    """从请求元数据中读取指定令牌，缺失时返回默认值。"""
    return request.META.get(header_name, default)


def _first_account(model, lookup_field, credential):
    """按令牌字段查询首个匹配账号。"""
    if not credential:
        return None
    return model.objects.filter(**{lookup_field: credential}).first()


def _deny(reason):
    """抛出统一格式的认证失败异常。"""
    raise exceptions.AuthenticationFailed(reason)


class AdminTokenAuthentication(BaseAuthentication):
    """后台接口认证：管理员或演示帐号使用独立令牌。"""

    def authenticate(self, request):
        credential = _header_value(request, ADMIN_TOKEN_HEADER, None)
        print('后台令牌校验开始')

        account = _first_account(User, 'admin_token', credential)
        if credential is None or account is None or account.role == END_USER_ROLE:
            _deny(ADMIN_FAILURE)

        print('后台令牌校验通过')
        return None


class TokenAuthentication(BaseAuthentication):
    """前台接口认证：求职者与平台普通用户使用访问令牌。"""

    def authenticate(self, request):
        credential = _header_value(request, FRONT_TOKEN_HEADER)
        if not credential:
            _deny(FRONT_FAILURE)

        print('前台令牌校验开始')

        seeker = _first_account(JobSeeker, 'token', credential)
        if seeker is not None:
            print('求职者令牌校验通过')
            return None

        account = _first_account(User, 'token', credential)
        if account is None or account.role in PRIVILEGED_ROLES:
            _deny(FRONT_FAILURE)

        print('前台令牌校验通过')
        return None