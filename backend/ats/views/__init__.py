"""视图聚合包：统一导出后台管理与招聘门户两组视图模块。"""

from ats.views import admin as admin_views
from ats.views import index as portal_views

__all__ = ["admin_views", "portal_views"]