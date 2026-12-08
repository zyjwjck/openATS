from datetime import datetime

from django.db.models import Count, Q
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from ats.models import (
    Label, Resume, ResumeQualityResult, SearchDocument, User,
)
from resume_search_engine import build_query_text
from search_index_service import search_documents


def _current_hr(request):
    """从 TOKEN 解析当前企业 HR；求职者、管理员或未登录返回 None。"""
    token = request.META.get('HTTP_TOKEN', '')
    if not token:
        return None
    return User.objects.filter(token=token, role='2', jd_role='1').first()


def _hr_reject():
    return APIResponse(code=1, msg='该功能仅企业HR可以使用')


@api_view(['GET'])
def options(request):
    """检索筛选项：标签、学历、性别。"""
    if not _current_hr(request):
        return _hr_reject()
    labels = Label.objects.filter(type__in=('skill', 'label', 'school')).order_by('type', 'title').values(
        'id', 'title', 'type'
    )
    return APIResponse(code=0, msg='查询成功', data={
        'labels': list(labels),
        'education': ['博士', '硕士', '本科', '大专', '高中', '不限'],
        'sex': [{'value': '男', 'label': '男'}, {'value': '女', 'label': '女'}],
        'salary': ['10以下', '10-20', '20-30', '30-50', '50以上'],
        'job_status': [
            {'value': value, 'label': label}
            for value, label in Resume.JOB_STATUS_CHOICES if value
        ],
    })


def _parse_salary_range(value):
    """解析薪资文本为 (下限, 上限)，单位 K。

    支持 '20-35'、'20'、'10以下'、'50以上'；无边界时上下限取 0 / 无穷大。
    """
    import re

    text = str(value or '').strip()
    if not text:
        return None
    numbers = [float(n) for n in re.findall(r'\d+(?:\.\d+)?', text)]
    if not numbers:
        return None
    if '以下' in text:
        return 0, numbers[0]
    if '以上' in text:
        return numbers[0], float('inf')
    low = numbers[0]
    high = numbers[-1] if len(numbers) > 1 else low
    return low, high


def _salary_overlaps(resume_salary, filter_range):
    """简历期望薪资与筛选区间有交集则返回 True。"""
    resume_range = _parse_salary_range(resume_salary)
    if not resume_range or not filter_range:
        return False
    return resume_range[0] <= filter_range[1] and resume_range[1] >= filter_range[0]


def _apply_filters(queryset, params):
    """应用独立筛选条件；keyword 搜索内容不参与 SQL 硬过滤。"""
    for field in ('school', 'education'):
        value = str(params.get(field) or '').strip()
        if value and value != '不限':
            queryset = queryset.filter(**{f'{field}__icontains': value})

    sex = str(params.get('sex') or '').strip()
    if sex:
        queryset = queryset.filter(sex=sex)

    job_status = str(params.get('job_status') or '').strip()
    if job_status:
        queryset = queryset.filter(job_status=job_status)

    # 期望岗位：支持多个关键词（逗号/空格分隔），任一命中即可
    expect_jd = str(params.get('expect_jd') or '').strip()
    if expect_jd:
        for keyword in [k.strip() for k in expect_jd.replace('，', ',').split(',') if k.strip()]:
            queryset = queryset.filter(expect_jd__icontains=keyword)

    # 期望城市
    intention_city = str(params.get('intention_city') or '').strip()
    if intention_city:
        queryset = queryset.filter(intention_city__icontains=intention_city)

    # 技能关键词：匹配技能标签名称或工作/项目 JSON 文本
    skill = str(params.get('skill') or '').strip()
    if skill:
        queryset = queryset.filter(
            Q(labels__title__icontains=skill)
            | Q(works__icontains=skill)
            | Q(projects__icontains=skill)
        )

    raw_labels = params.get('label_ids') or []
    if isinstance(raw_labels, str):
        raw_labels = [item for item in raw_labels.split(',') if item]
    label_ids = sorted({int(item) for item in raw_labels if str(item).isdigit()})
    if label_ids:
        if str(params.get('label_mode', 'all')).lower() == 'any':
            queryset = queryset.filter(labels__id__in=label_ids)
        else:
            queryset = queryset.annotate(
                matched_label_count=Count('labels', filter=Q(labels__id__in=label_ids), distinct=True)
            ).filter(matched_label_count=len(label_ids))

    quality_level = str(params.get('quality_level') or '').strip()
    if quality_level:
        quality_ids = ResumeQualityResult.objects.filter(level=quality_level).values('resume_id')
        queryset = queryset.filter(id__in=quality_ids)

    # 期望薪资：按数值区间重叠过滤（如 20-30 命中 25-40）
    salary_filter = _parse_salary_range(params.get('expect_salary'))
    if salary_filter:
        matched_ids = [
            resume_id for resume_id, salary in queryset.values_list('id', 'expect_salary')
            if _salary_overlaps(salary, salary_filter)
        ]
        queryset = queryset.filter(id__in=matched_ids)

    return queryset.distinct()


def _filter_reasons(params):
    reasons = []
    if str(params.get('school') or '').strip():
        reasons.append('院校筛选')
    if str(params.get('education') or '').strip() and params.get('education') != '不限':
        reasons.append('学历筛选')
    if str(params.get('sex') or '').strip():
        reasons.append('性别筛选')
    if str(params.get('job_status') or '').strip():
        reasons.append('求职状态筛选')
    if str(params.get('expect_jd') or '').strip():
        reasons.append('期望岗位筛选')
    if str(params.get('intention_city') or '').strip():
        reasons.append('期望城市筛选')
    if str(params.get('skill') or '').strip():
        reasons.append('技能筛选')
    if str(params.get('expect_salary') or '').strip():
        reasons.append('期望薪资筛选')
    if params.get('label_ids'):
        reasons.append('标签筛选')
    if str(params.get('quality_level') or '').strip():
        reasons.append('质量筛选')
    return reasons


@api_view(['POST'])
def search(request):
    """HR 全网简历检索：筛选条件硬过滤 + 搜索条件全局 BM25/向量打分排序。"""
    if not _current_hr(request):
        return _hr_reject()

    params = request.data if hasattr(request.data, 'get') else {}
    queryset = _apply_filters(
        Resume.objects.select_related('user').prefetch_related('labels').all(), params
    )
    queryset = queryset.order_by('-id')
    total = queryset.count()

    try:
        page = max(1, int(params.get('page', 1)))
    except (TypeError, ValueError):
        page = 1
    try:
        page_size = min(100, max(1, int(params.get('page_size', 20))))
    except (TypeError, ValueError):
        page_size = 20

    mode = str(params.get('mode') or 'hybrid')
    if mode not in ('hybrid', 'text', 'semantic'):
        mode = 'hybrid'
    query_text = build_query_text(params)
    semantic_available = False
    score_map = {}

    all_ids = list(queryset.values_list('id', flat=True))
    index_times = dict(SearchDocument.objects.filter(
        entity_type='resume', object_id__in=all_ids
    ).values_list('object_id', 'indexed_at'))

    if query_text:
        allowed_ids = all_ids
        score_map, semantic_available = search_documents(
            'resume', query_text, allowed_ids=allowed_ids, mode=mode
        )
        # 先按匹配度降序；相同匹配度按索引更新时间降序（新的在前），再按 id 兜底
        ordered_ids = sorted(
            allowed_ids,
            key=lambda item: (
                score_map.get(item, {}).get('score', 0.0),
                index_times.get(item) or datetime.min,
                item,
            ),
            reverse=True,
        )
    else:
        ordered_ids = sorted(
            all_ids,
            key=lambda item: (index_times.get(item) or datetime.min, item),
            reverse=True,
        )

    start = (page - 1) * page_size
    paged_ids = ordered_ids[start:start + page_size]
    resume_map = {
        resume.id: resume
        for resume in queryset.filter(id__in=paged_ids)
    }
    resumes = [resume_map[item] for item in paged_ids if item in resume_map]

    quality_map = {
        item.resume_id: item
        for item in ResumeQualityResult.objects.filter(resume_id__in=paged_ids)
    }
    filter_reasons = _filter_reasons(params)

    results = []
    for resume in resumes:
        score_item = score_map.get(resume.id, {})
        text_score = score_item.get('text_score') or 0.0
        vector_score = score_item.get('vector_score')
        reasons = list(score_item.get('reasons', [])) + list(filter_reasons)
        if query_text and vector_score is not None and vector_score >= 0.6:
            reasons.append('语义相似')

        final_score = (score_item.get('score') or 0.0) * 100
        quality = quality_map.get(resume.id)
        results.append({
            'id': resume.id,
            'user': resume.user_id,
            'username': resume.user.username if resume.user else '',
            'name': resume.name or '',
            'sex': resume.sex or '',
            'birthday': resume.birthday or '',
            'education': resume.education or '',
            'school': resume.school or '',
            'intention_city': resume.intention_city or '',
            'expect_salary': resume.expect_salary or '',
            'expect_jd': resume.expect_jd or '',
            'job_status': resume.job_status or '',
            'email': resume.email or '',
            'mobile': resume.mobile or '',
            'label_titles': [label.title for label in resume.labels.all() if label.title],
            'works': resume.works or [],
            'educations': resume.educations or [],
            'projects': resume.projects or [],
            'quality_level': quality.level if quality else '',
            'quality_score': quality.overall_score if quality else 0,
            'score': round(final_score, 1),
            'text_score': round(text_score * 100, 1),
            'semantic_score': round((vector_score or 0.0) * 100, 1),
            'match_reasons': reasons[:8],
        })

    return APIResponse(code=0, msg='查询成功', data={
        'list': results,
        'total': total,
        'page': page,
        'page_size': page_size,
        'mode': mode,
        'has_query': bool(query_text),
        'semantic_available': semantic_available,
    })
