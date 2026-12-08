import os
import uuid
from pathlib import Path

from django.conf import settings
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Company, SiteConfig
from ats.serializers import CompanySerializer, SiteConfigSerializer

# 站点 Logo 上传：格式与大小限制
LOGO_ALLOWED_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.svg'}
LOGO_MAX_BYTES = 2 * 1024 * 1024
LOGO_DIR = Path(settings.MEDIA_ROOT) / 'logo'


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get("keyword", None)
    if keyword:
        companys = Company.objects.filter(title__contains=keyword).order_by('-id')
    else:
        companys = Company.objects.all().order_by('-id')
    serializer = CompanySerializer(companys, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def detail(request):
    pk = request.GET.get('id', -1)
    try:
        company = Company.objects.get(pk=pk)
        serializer = CompanySerializer(company)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    except Company.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')


@api_view(['POST'])
def create(request):
    serializer = CompanySerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        company = Company.objects.get(pk=pk)
    except Company.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = CompanySerializer(company, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Company.objects.filter(id__in=ids_arr).delete()
    except Company.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')


@api_view(['GET'])
def get_official_url(request):
    config = SiteConfig.objects.first()
    if not config:
        return APIResponse(code=0, msg='查询成功', data={'official_url': ''})
    serializer = SiteConfigSerializer(config)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def save_official_url(request):
    config = SiteConfig.objects.first()
    if not config:
        config = SiteConfig()
    config.site_title = request.data.get('site_title', '') or ''
    config.site_description = request.data.get('site_description', '') or ''
    config.site_keywords = request.data.get('site_keywords', '') or ''
    config.theme_color = request.data.get('theme_color', '') or ''
    config.official_url = request.data.get('official_url', '') or ''
    config.icp = request.data.get('icp', '') or ''
    config.public_security = request.data.get('public_security', '') or ''
    config.publish_number = request.data.get('publish_number', '') or ''
    config.credit_code = request.data.get('credit_code', '') or ''
    config.copyright = request.data.get('copyright', '') or ''
    logo = request.data.get('logo')
    if logo is not None:
        config.logo = logo or ''
    config.save()
    serializer = SiteConfigSerializer(config)
    return APIResponse(code=0, msg='保存成功', data=serializer.data)


@api_view(['POST'])
def upload_logo(request):
    """上传站点 Logo：校验格式与大小后保存到 upload/logo/。"""
    uploaded = request.FILES.get('file')
    if not uploaded:
        return APIResponse(code=1, msg='未选择文件')

    suffix = Path(uploaded.name).suffix.lower()
    if suffix not in LOGO_ALLOWED_EXT:
        return APIResponse(code=1, msg='仅支持 png/jpg/jpeg/webp/svg 格式')
    if uploaded.size > LOGO_MAX_BYTES:
        return APIResponse(code=1, msg='Logo 大小不能超过 2MB')

    LOGO_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"site_{uuid.uuid4().hex[:12]}{suffix}"
    destination = LOGO_DIR / filename
    with destination.open('wb') as target:
        for chunk in uploaded.chunks():
            target.write(chunk)

    return APIResponse(code=0, msg='上传成功', data={
        'filename': filename,
        'url': f"/upload/logo/{filename}",
    })
