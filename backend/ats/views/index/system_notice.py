# Create your views here.
from django.db.models import Q
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import SystemNotice, User
from ats.serializers import SystemNoticeSerializer


def _visible_notices(request):
    """解析登录态并构建通知可见范围：广播（recipient 为空）或命中当前用户。"""
    audience = Q(recipient__isnull=True)
    token = request.META.get('HTTP_TOKEN', '')
    if token:
        recipient = User.objects.filter(token=token).first()
        if recipient:
            audience |= Q(recipient=recipient)
    source = request.GET.get('source', 'all')
    scope = Q(source=source) | Q(source='all') | Q(source__isnull=True)
    return SystemNotice.objects.filter(scope & audience).order_by('-create_time')


@api_view(['GET'])
def list_api(request):
    notices = _visible_notices(request)
    return APIResponse(
        code=0, msg='查询成功',
        data=SystemNoticeSerializer(notices, many=True).data,
    )