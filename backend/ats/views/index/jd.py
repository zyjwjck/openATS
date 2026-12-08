import json

from rest_framework.decorators import api_view

from ats import utils
from ats.handler import APIResponse
from ats.models import Jd, JobSeeker
from ats.serializers import (
    JdSerializer, ListJdSerializer, DetailJdSerializer, UpdateJdSerializer,
)

JSON_FIELDS = ('skills', 'recruit_types')

SIMILAR_JD_LIMIT = 6
SIMILAR_CLASSIFICATION_BOOST = 1.15


def build_similar_jd_query_text(jd):
    """与 build_ai_search_jd_text 对齐的岗位查询文本，用于岗位间相似度计算。"""
    parts = [jd.title or '']
    if jd.classification_id and jd.classification:
        parts.append(jd.classification.title or '')
    parts.extend([jd.jd_type or '', jd.location or '', jd.education or '',
                  jd.work_expe or '', jd.salary or ''])
    skills = jd.skills if isinstance(jd.skills, list) else []
    parts.extend(str(s) for s in skills)
    return ' '.join(str(p) for p in parts if p)


@api_view(['GET'])
def similar_jds(request):
    """全站范围内按混合检索相似度返回与当前岗位相似的岗位。"""
    raw_id = request.query_params.get('id', '')
    try:
        source_id = int(raw_id)
    except (ValueError, TypeError):
        return APIResponse(code=0, msg='查询成功', data=[])
    source = Jd.objects.filter(pk=source_id, status='0').first()
    if not source:
        return APIResponse(code=0, msg='查询成功', data=[])

    candidates = list(Jd.objects.filter(status='0').exclude(pk=source_id))
    if not candidates:
        return APIResponse(code=0, msg='查询成功', data=[])

    from search_index_service import search_documents

    query_text = build_similar_jd_query_text(source)
    allowed_ids = [item.id for item in candidates]
    score_map, _ = search_documents('jd', query_text, allowed_ids=allowed_ids, mode='hybrid')

    source_classification_id = source.classification_id
    ranked = []
    for item in candidates:
        score = float((score_map.get(item.id) or {}).get('score') or 0.0)
        if score <= 0:
            continue
        if source_classification_id and item.classification_id == source_classification_id:
            score = min(1.0, score * SIMILAR_CLASSIFICATION_BOOST)
        ranked.append((score, item.pv or 0, item))

    ranked.sort(key=lambda entry: (entry[0], entry[1]), reverse=True)
    result = [entry[2] for entry in ranked[:SIMILAR_JD_LIMIT]]
    return APIResponse(code=0, msg='查询成功', data=ListJdSerializer(result, many=True).data)


def normalize_jd_payload(data):
    """把 multipart 提交的 JSON 字符串字段还原为列表，兼容后台手填的逗号分隔文本。"""
    if hasattr(data, 'getlist'):
        payload = {}
        for key in data.keys():
            values = data.getlist(key)
            payload[key] = values[0] if len(values) == 1 else values
    else:
        payload = dict(data)
    for field in JSON_FIELDS:
        raw = payload.get(field)
        if isinstance(raw, str):
            try:
                payload[field] = json.loads(raw)
            except (ValueError, TypeError):
                payload[field] = [item.strip() for item in raw.split(',') if item.strip()]
        elif raw is None:
            payload[field] = []
    return payload


def _log_invalid(request, serializer):
    """统一记录序列化器校验失败详情，便于定位前端提交问题。"""
    print(serializer.errors)
    utils.log_error(request, '参数错误')


def _increment_counter(request, field):
    """对指定计数字段加一，返回最新岗位数据。"""
    try:
        jd = Jd.objects.get(pk=request.query_params.get('id', -1))
        setattr(jd, field, getattr(jd, field) + 1)
        jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='操作成功', data=JdSerializer(jd).data)


@api_view(['GET'])
def list_user_jd_api(request):
    user_id = request.query_params.get('userId')
    if user_id:
        jds = Jd.objects.filter(user=user_id).order_by('-create_time')
        return APIResponse(code=0, msg='查询成功', data=JdSerializer(jds, many=True).data)


@api_view(['POST'])
def create(request):
    serializer = JdSerializer(data=normalize_jd_payload(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    _log_invalid(request, serializer)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    try:
        jd = Jd.objects.get(pk=request.query_params.get('id', -1))
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = UpdateJdSerializer(jd, data=normalize_jd_payload(request.data))
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    _log_invalid(request, serializer)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def update_status(request):
    """HR 端仅切换自己岗位的上下架状态（0=上架, 1=下架）。"""
    pk = request.query_params.get('id', -1)
    status = request.query_params.get('status')
    user_id = request.query_params.get('userId')
    if status not in ('0', '1'):
        return APIResponse(code=1, msg='状态参数不合法')
    try:
        jd = Jd.objects.get(pk=pk)
    except Jd.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')
    if user_id and str(jd.user_id) != str(user_id):
        return APIResponse(code=1, msg='无权操作该岗位')
    jd.status = status
    jd.save(update_fields=['status'])
    return APIResponse(code=0, msg='更新成功', data={'id': jd.id, 'status': jd.status})


@api_view(['POST'])
def delete(request):
    ids = request.query_params.get('ids', '')
    Jd.objects.filter(id__in=ids.split(',')).delete()
    return APIResponse(code=0, msg='删除成功')


@api_view(['GET'])
def list_api(request):
    params = request.query_params
    sort = params.get('sort', 'recent')
    order = '-pv' if sort in ('hot', 'recommend') else '-create_time'

    jds = Jd.objects.filter(status='0')
    simple_lookups = {
        'label': 'labels',
        'location': 'location__contains',
        'education': 'education',
        'age': 'age',
        'jd_type': 'jd_type',
    }
    for param, lookup in simple_lookups.items():
        value = params.get(param)
        if not value:
            continue
        if param in ('education', 'age') and value == '不限':
            continue
        jds = jds.filter(**{lookup: value})

    c = params.get('c')
    if c and str(c).isdigit() and int(c) > -1:
        jds = jds.filter(classification_id=c)
    company = params.get('company')
    if company and str(company).isdigit():
        jds = jds.filter(company_id=company)

    recruit_type = params.get('recruit_type')
    if recruit_type:
        names = [name for name in str(recruit_type).split(',') if name]
        jds = jds.filter(recruit_types__title__in=names).distinct()

    salary_ranges = {
        '0-10': (0, 10),
        '10-20': (10, 20),
        '20-30': (20, 30),
        '30-50': (30, 50),
        '50-100': (50, 100),
        '100+': (100, 1000000),
    }
    salary = params.get('salary')
    if salary in salary_ranges:
        lo, hi = salary_ranges[salary]
        jds = jds.filter(salary_min__lte=hi)
        if lo > 0:
            jds = jds.filter(salary_max__gte=lo)

    keyword = str(params.get('keyword') or '').strip()
    if keyword:
        from search_index_service import search_documents

        allowed_ids = list(jds.values_list('id', flat=True))
        score_map, _ = search_documents('jd', keyword, allowed_ids=allowed_ids, mode='hybrid')
        ranked_ids = sorted(score_map, key=lambda item: score_map[item]['score'], reverse=True)
        ranked_ids.extend(item for item in allowed_ids if item not in score_map)
        rank = {item: index for index, item in enumerate(ranked_ids)}
        jds = sorted(list(jds), key=lambda item: rank.get(item.id, len(rank)))
    else:
        jds = jds.order_by(order)
    return APIResponse(code=0, msg='查询成功', data=ListJdSerializer(jds, many=True).data)


@api_view(['GET'])
def detail(request):
    try:
        jd = Jd.objects.get(pk=request.query_params.get('id', -1))
        jd.pv += 1
        jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '对象不存在')
        return APIResponse(code=1, msg='对象不存在')
    return APIResponse(code=0, msg='查询成功', data=JdSerializer(jd).data)


@api_view(['POST'])
def increaseBlockCount(request):
    return _increment_counter(request, 'block_count')


@api_view(['POST'])
def increaseRecommendCount(request):
    return _increment_counter(request, 'recommend_count')


@api_view(['POST'])
def blockJd(request):
    try:
        username = request.query_params.get('username')
        jd_id = request.query_params.get('jdId')
        if username and jd_id:
            user = JobSeeker.objects.get(username=username)
            jd = Jd.objects.get(pk=jd_id)
            if user not in jd.blocked.all():
                jd.blocked.add(user)
                jd.block_count += 1
                jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    return APIResponse(code=0, msg='操作成功', data=JdSerializer(jd).data)


@api_view(['POST'])
def unblockJd(request):
    try:
        username = request.query_params.get('username')
        jd_id = request.query_params.get('jdId')
        if username and jd_id:
            user = JobSeeker.objects.get(username=username)
            jd = Jd.objects.get(pk=jd_id)
            if user in jd.blocked.all():
                jd.blocked.remove(user)
                jd.block_count -= 1
                jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    return APIResponse(code=0, msg='操作成功')


@api_view(['GET'])
def getBlockedJdList(request):
    username = request.query_params.get('username')
    if not username:
        return APIResponse(code=1, msg='username不能为空')
    try:
        user = JobSeeker.objects.get(username=username)
        jds = user.blocked_jds.all()
        return APIResponse(code=0, msg='操作成功', data=ListJdSerializer(jds, many=True).data)
    except Exception as exc:
        utils.log_error(request, '操作失败' + str(exc))
        return APIResponse(code=1, msg='获取屏蔽岗位失败')


@api_view(['POST'])
def addFavoriteUser(request):
    try:
        username = request.query_params.get('username')
        jd_id = request.query_params.get('jdId')
        if username and jd_id:
            user = JobSeeker.objects.get(username=username)
            jd = Jd.objects.get(pk=jd_id)
            if user not in jd.collect.all():
                jd.collect.add(user)
                jd.collect_count += 1
                jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    return APIResponse(code=0, msg='操作成功', data=DetailJdSerializer(jd).data)


@api_view(['POST'])
def removeFavoriteUser(request):
    try:
        username = request.query_params.get('username')
        jd_id = request.query_params.get('jdId')
        if username and jd_id:
            user = JobSeeker.objects.get(username=username)
            jd = Jd.objects.get(pk=jd_id)
            if user in jd.collect.all():
                jd.collect.remove(user)
                jd.collect_count -= 1
                jd.save()
    except Jd.DoesNotExist:
        utils.log_error(request, '操作失败')
        return APIResponse(code=1, msg='操作失败')
    return APIResponse(code=0, msg='操作成功')


@api_view(['GET'])
def getFavoriteJdList(request):
    username = request.query_params.get('username')
    if not username:
        return APIResponse(code=1, msg='username不能为空')
    try:
        user = JobSeeker.objects.get(username=username)
        jds = user.collect_jds.all()
        return APIResponse(code=0, msg='操作成功', data=ListJdSerializer(jds, many=True).data)
    except Exception as exc:
        utils.log_error(request, '操作失败' + str(exc))
        return APIResponse(code=1, msg='获取收藏失败')
