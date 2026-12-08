"""启动时环境装配：集中设置 Django 设置模块的环境变量。"""

import os

SETTINGS_ENV = "DJANGO_SETTINGS_MODULE"
DEFAULT_SETTINGS = "config.settings"


def ensure_settings():
    """确保当前进程指向本项目的设置模块。"""
    os.environ.setdefault(SETTINGS_ENV, DEFAULT_SETTINGS)
