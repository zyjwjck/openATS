from rest_framework.decorators import api_view

from ats.models import RecruitType
from ats.serializers import RecruitTypeSerializer
from ats.views.list_kit import list_response


@api_view(['GET'])
def list_api(request):
    queryset = RecruitType.objects.all().order_by('id')
    return list_response(request, queryset, RecruitTypeSerializer)
