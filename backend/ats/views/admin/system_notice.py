from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import SystemNotice
from ats.serializers import SystemNoticeSerializer


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get("keyword", None)
    if keyword:
        notices = SystemNotice.objects.filter(title__contains=keyword).order_by('-create_time')
    else:
        notices = SystemNotice.objects.all().order_by('-create_time')
    serializer = SystemNoticeSerializer(notices, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def create(request):
    serializer = SystemNoticeSerializer(data=request.data)
    if serializer.is_valid():
        # 有 send_time → 待发送(is_pending=True)；无 send_time → 立即发送(is_pending=False)
        is_pending = serializer.validated_data.get('send_time') is not None
        serializer.save(is_pending=is_pending)
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        system_notice = SystemNotice.objects.get(pk=pk)
    except SystemNotice.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = SystemNoticeSerializer(system_notice, data=request.data)
    if serializer.is_valid():
        # 有 send_time → 待发送(is_pending=True)；无 send_time → 立即发送(is_pending=False)
        send_time = serializer.validated_data.get('send_time', system_notice.send_time)
        serializer.save(is_pending=send_time is not None)
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        SystemNotice.objects.filter(id__in=ids_arr).delete()
    except SystemNotice.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')
