from django.apps import AppConfig


class AtsConfig(AppConfig):
    """当前业务应用的 Django 配置"""
    name = 'ats'
    default_auto_field = 'django.db.models.BigAutoField'

    def ready(self):
        from ats import search_signals  # noqa: F401
        from ats.notice_scheduler import start_scheduler  # noqa: F401