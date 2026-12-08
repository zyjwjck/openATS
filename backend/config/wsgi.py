"""WSGI 部署入口：暴露 ``application`` 供同步服务器加载。"""
import os

from django.core.wsgi import get_wsgi_application


def create_application():
    """初始化项目设置并返回 WSGI 应用对象"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    return get_wsgi_application()


application = create_application()
