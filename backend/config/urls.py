"""项目根路由：注册 Django 管理后台与业务应用路由。"""
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from config.settings import MEDIA_ROOT, MEDIA_URL


# 基础路由：管理后台 + 业务应用
base_routes = [
    path('admin/', admin.site.urls),
    path('ats/', include('ats.urls')),
]

# 开发环境下追加媒体文件访问路由
urlpatterns = base_routes + static(MEDIA_URL, document_root=MEDIA_ROOT)
