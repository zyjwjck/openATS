from django.db.models import Q
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Haibao
from ats.serializers import HaibaoSerializer


@api_view(['GET'])
def list_api(request):
    """用户端只读：按展示位置返回海报，"全部"位置的海报在所有位置都展示。"""
    haibaos = Haibao.objects.all().order_by('-create_time')
    position = request.query_params.get('position')
    if position:
        haibaos = haibaos.filter(Q(position='全部') | Q(position=position))
    return APIResponse(code=0, msg='查询成功', data=HaibaoSerializer(haibaos, many=True).data)