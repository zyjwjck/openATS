"""隐私协议同意记录的统一写入入口。"""
from ats.models import PrivacyConsent
from ats.utils import get_ip

DEFAULT_PRIVACY_VERSION = '2026-01'


def is_agreed(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or '').strip().lower() in ('1', 'true', 'yes', 'on')


def record_privacy_consent(user, user_type, source, request=None, agreed=True, version=None):
    """尽力记录一次同意，写日志失败不影响注册/登录主流程。"""
    try:
        PrivacyConsent.objects.create(
            user_id=user.pk,
            user_type=user_type,
            version=version or DEFAULT_PRIVACY_VERSION,
            agreed=is_agreed(agreed),
            source=source,
            ip=get_ip(request) if request is not None else None,
        )
    except Exception as exc:
        print('[privacy] 记录同意失败:', exc)
