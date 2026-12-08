from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import Jd, User
from ats.serializers import JdSerializer

import json

JSON_FIELDS = ['skills', 'recruit_types']


def _coerce_json_fields(data):
    """技能标签以 JSON 字符串（HR）或逗号分隔文本（后台手填）提交，解析为列表后交给序列化器。
    统一转成普通 dict，避免 QueryDict 列表包裹干扰校验。"""
    if hasattr(data, 'getlist'):  # QueryDict / MultiValueDict
        d = {}
        for k in data.keys():
            lst = data.getlist(k)
            d[k] = lst[0] if len(lst) == 1 else lst
    else:
        d = dict(data)
    for f in JSON_FIELDS:
        v = d.get(f)
        if isinstance(v, str):
            try:
                d[f] = json.loads(v)
            except (ValueError, TypeError):
                d[f] = [x.strip() for x in v.split(',') if x.strip()]
        elif v is None:
            d[f] = []
    return d


@api_view(['GET'])
def list_api(request):
    jds = Jd.objects.all()

    keyword = request.GET.get("keyword")
    if keyword:
        jds = jds.filter(title__contains=keyword)

    # 分类 / 公司（外键 id）
    classification = request.GET.get("classification")
    if classification and str(classification).isdigit():
        jds = jds.filter(classification_id=int(classification))
    company = request.GET.get("company")
    if company and str(company).isdigit():
        jds = jds.filter(company_id=int(company))
    # 归属 HR（b_user.id）
    hr_user = request.GET.get("user")
    if hr_user and str(hr_user).isdigit():
        jds = jds.filter(user_id=int(hr_user))

    # 状态（0=上架 1=下架）
    status = request.GET.get("status")
    if status in ('0', '1'):
        jds = jds.filter(status=status)

    # 岗位类型 / 学历 / 经验 / 地点
    jd_type = request.GET.get("jd_type")
    if jd_type:
        jds = jds.filter(jd_type=jd_type)
    education = request.GET.get("education")
    if education and education != '不限':
        jds = jds.filter(education=education)
    work_expe = request.GET.get("work_expe")
    if work_expe and work_expe != '不限':
        jds = jds.filter(work_expe=work_expe)
    location = request.GET.get("location")
    if location:
        jds = jds.filter(location__contains=location)

    # 招聘类型（校招/社招，多对多）
    recruit_type = request.GET.get("recruit_type")
    if recruit_type:
        names = [x for x in str(recruit_type).split(',') if x]
        jds = jds.filter(recruit_types__title__in=names).distinct()

    jds = jds.order_by('-create_time')
    serializer = JdSerializer(jds, many=True)
    return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def detail(request):
    pk = request.GET.get('id', -1)
    try:
        jd = Jd.objects.get(pk=pk)
        serializer = JdSerializer(jd)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')


@api_view(['POST'])
def create(request):
    serializer = JdSerializer(data=_coerce_json_fields(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id', -1)
    try:
        jd = Jd.objects.get(pk=pk)
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = JdSerializer(jd, data=_coerce_json_fields(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def update_status(request):
    """仅切换上下架状态（0=上架, 1=下架）。
    单独开接口的原因：update 走全量序列化器，只提交 status 会把其它字段清空。"""
    pk = request.GET.get('id', -1)
    status = request.GET.get('status', None)
    if status not in ('0', '1'):
        return APIResponse(code=1, msg='状态参数不合法')
    try:
        jd = Jd.objects.get(pk=pk)
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    jd.status = status
    jd.save(update_fields=['status'])
    return APIResponse(code=0, msg='更新成功', data={'id': jd.id, 'status': jd.status})


@api_view(['POST'])
def delete(request):
    ids = request.GET.get('ids')
    try:
        ids_arr = ids.split(',')
        Jd.objects.filter(id__in=ids_arr).delete()
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='删除成功')


@api_view(['GET'])
def hr_list(request):
    """后台岗位归属 HR 的下拉选项（企业用户）"""
    hrs = User.objects.filter(role='2', status='0').order_by('username')
    data = [
        {
            'id': hr.id,
            'username': hr.username,
            'label': hr.username + (f'（{hr.nickname}）' if hr.nickname else ''),
            'company_title': hr.company.title if hr.company_id and hr.company.title else '',
        }
        for hr in hrs
    ]
    return APIResponse(code=0, msg='查询成功', data=data)
