"""把核心模型注册到 Django 管理后台。"""
from django.contrib import admin

from ats.models import Classification, Jd, Label, User

for model in (Classification, Label, Jd, User):
    admin.site.register(model)