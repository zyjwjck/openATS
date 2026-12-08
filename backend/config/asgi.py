"""ASGI 部署入口：暴露 ``application`` 供异步服务器加载。"""
import os

from django.core.asgi import get_asgi_application


def build_application():
    """按项目设置构建 ASGI 可调用对象"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    return get_asgi_application()


application = build_application()
