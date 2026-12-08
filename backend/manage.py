#!/usr/bin/env python
"""命令行入口：装配环境后把参数交给 Django 分发器。"""
import sys

from config.bootstrap import ensure_settings


def main():
    ensure_settings()
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
