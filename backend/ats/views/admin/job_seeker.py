from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import JobSeeker
from ats.privacy import record_privacy_consent
from ats.serializers import JobSeekerSerializer
from ats.utils import md5value


@api_view(['GET'])
def list_api(request):
    keyword = request.GET.get("keyword", None)
    if keyword:
        seekers = JobSeeker.objects.filter(username__contains=keyword).order_by('-create_time')
    else:
        seekers = JobSeeker.objects.all().order_by('-create_time')
    serializer = JobSeekerSerializer(seekers, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['POST'])
def create(request):
    data = request.data.copy()
    if 'password' in data:
        data['password'] = md5value(data['password'])
    serializer = JobSeekerSerializer(data=data)
    if serializer.is_valid():
        seeker = serializer.save()
        record_privacy_consent(seeker, 'jobseeker', 'admin_create', request, agreed=False)
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        seeker = JobSeeker.objects.get(pk=pk)
    except JobSeeker.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    data = request.data.copy()
    if 'username' in data:
        del data['username']
    if 'password' in data:
        data['password'] = md5value(data['password'])

    serializer = JobSeekerSerializer(seeker, data=data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        JobSeeker.objects.filter(id__in=ids_arr).delete()
    except JobSeeker.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')
