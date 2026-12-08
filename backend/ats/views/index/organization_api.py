from rest_framework.decorators import api_view

from ats import utils
from ats.handler import APIResponse
from ats.models import Company, SiteConfig, User
from ats.serializers import CompanySerializer, SiteConfigSerializer


def _log_invalid_params(request, serializer):
    """统一记录参数校验失败详情，便于定位前端提交问题。"""
    print(serializer.errors)
    utils.log_error(request, '参数错误')


@api_view(['GET'])
def list_api(request):
    keyword = request.query_params.get('keyword')
    company_list = Company.objects.all().order_by('-id')
    if keyword:
        company_list = company_list.filter(title__contains=keyword)
    return APIResponse(code=0, msg='查询成功', data=CompanySerializer(company_list, many=True).data)


@api_view(['GET'])
def detail_api(request):
    company_id = request.query_params.get('id')
    if not company_id:
        return APIResponse(code=1, msg='id不能为空')
    try:
        company = Company.objects.get(pk=company_id)
    except Company.DoesNotExist:
        return APIResponse(code=1, msg='公司不存在')
    return APIResponse(code=0, msg='查询成功', data=CompanySerializer(company).data)


@api_view(['GET'])
def official_url(request):
    config = SiteConfig.objects.first()
    if not config:
        blank = {field: '' for field in (
            'site_title', 'site_description', 'site_keywords', 'theme_color',
            'official_url', 'icp', 'public_security',
            'publish_number', 'credit_code', 'copyright',
        )}
        return APIResponse(code=0, msg='查询成功', data=blank)
    return APIResponse(code=0, msg='查询成功', data=SiteConfigSerializer(config).data)


@api_view(['GET'])
def list_user_company_api(request):
    user_id = request.query_params.get('userId')
    if user_id:
        owner = User.objects.filter(id=user_id).first()
        company = owner.company if owner else None
        payload = [CompanySerializer(company).data] if company else []
        return APIResponse(code=0, msg='查询成功', data=payload)


@api_view(['POST'])
def create(request):
    user_id = request.data.get('user')
    owner = User.objects.filter(id=user_id).first() if user_id else None
    if owner and owner.company:
        return APIResponse(code=1, msg='已创建过了')

    serializer = CompanySerializer(data=request.data)
    if serializer.is_valid():
        company = serializer.save()
        if owner:
            owner.company = company
            owner.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    _log_invalid_params(request, serializer)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    try:
        company = Company.objects.get(pk=request.query_params.get('id', -1))
    except Company.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = CompanySerializer(company, data=request.data)
    if not serializer.is_valid():
        _log_invalid_params(request, serializer)
        return APIResponse(code=1, msg='更新失败')
    serializer.save()
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def delete(request):
    ids = request.query_params.get('ids', '')
    Company.objects.filter(id__in=ids.split(',')).delete()
    return APIResponse(code=0, msg='删除成功')