import json

from rest_framework.decorators import api_view

from ats import utils
from ats.handler import APIResponse
from ats.models import Label, Resume
from ats.serializers import ResumeSerializer

EXPERIENCE_FIELDS = ('educations', 'works', 'projects')


def _coerce_experience_fields(payload):
    """把 multipart 提交的 JSON 字符串经历字段还原为列表后交给序列化器。"""
    if hasattr(payload, 'getlist'):
        coerced = {}
        for key in payload.keys():
            values = payload.getlist(key)
            coerced[key] = values[0] if len(values) == 1 else values
    else:
        coerced = dict(payload)
    for field in EXPERIENCE_FIELDS:
        raw = coerced.get(field)
        if not isinstance(raw, str):
            continue
        try:
            coerced[field] = json.loads(raw)
        except (ValueError, TypeError):
            coerced[field] = []
    return coerced


def _log_invalid(request, serializer):
    """统一记录参数校验失败详情，便于定位前端提交问题。"""
    print(serializer.errors)
    utils.log_error(request, '参数错误')


@api_view(['GET'])
def detail(request):
    user = request.query_params.get('user', -1)
    resume = Resume.objects.filter(user=user).first()
    if resume:
        return APIResponse(code=0, msg='查询成功', data=ResumeSerializer(resume).data)
    return APIResponse(code=1, msg='不存在')


@api_view(['POST'])
def create(request):
    if Resume.objects.filter(user=request.data['user']).exists():
        return APIResponse(code=1, msg='已创建过了')

    serializer = ResumeSerializer(data=_coerce_experience_fields(request.data))
    if serializer.is_valid():
        resume = serializer.save()
        # 简历保存成功后异步触发 STAR 质量评估，不阻塞保存接口
        try:
            from ats.resume_quality_service import trigger_resume_quality_async
            trigger_resume_quality_async(resume.id)
        except Exception as e:
            print(f'触发简历质量评估失败: {e}')
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    _log_invalid(request, serializer)
    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update(request):
    try:
        resume = Resume.objects.get(pk=request.query_params.get('id', -1))
    except Resume.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    serializer = ResumeSerializer(resume, data=_coerce_experience_fields(request.data), partial=True)
    if serializer.is_valid():
        serializer.save()
        # 每次提交简历后触发一次 STAR 质量评估（强制重算，反映最新内容）
        try:
            from ats.resume_quality_service import trigger_resume_quality_async
            trigger_resume_quality_async(resume.id, force=True)
        except Exception as e:
            print(f'触发简历质量评估失败: {e}')
        return APIResponse(code=0, msg='查询成功', data=serializer.data)
    _log_invalid(request, serializer)
    return APIResponse(code=1, msg='更新失败')


@api_view(['POST'])
def update_label(request):
    """设置简历标签（HR 在投递管理中给简历打标签）"""
    user = request.query_params.get('user')
    if user is None:
        return APIResponse(code=1, msg='user不能为空')

    resume = Resume.objects.filter(user=user).first()
    if not resume:
        return APIResponse(code=1, msg='该用户暂无简历')

    raw = request.query_params.get('labels', '')
    ids = [item for item in str(raw).split(',') if item] if raw else []
    labels = Label.objects.filter(id__in=ids, type='skill')

    resume.labels.set(labels)
    return APIResponse(code=0, msg='保存成功', data={
        'label_titles': [label.title for label in resume.labels.all()]
    })


@api_view(['GET'])
def quality_result(request):
    """查询某用户简历的 STAR 质量评估结果。"""
    from ats.models import ResumeQualityResult
    from ats.serializers import ResumeQualityResultSerializer

    user = request.query_params.get('user', -1)
    resume = Resume.objects.filter(user=user).first()
    if not resume:
        return APIResponse(code=0, msg='暂无简历', data=None)

    result = ResumeQualityResult.objects.filter(resume=resume).first()
    if not result:
        return APIResponse(code=0, msg='暂无评估结果', data=None)
    return APIResponse(code=0, msg='查询成功', data=ResumeQualityResultSerializer(result).data)


@api_view(['POST'])
def reevaluate(request):
    """手动重新触发 STAR 质量评估。"""
    from ats.models import ResumeQualityResult
    from ats.resume_quality_service import trigger_resume_quality_async

    user = request.query_params.get('user', -1)
    resume = Resume.objects.filter(user=user).first()
    if not resume:
        return APIResponse(code=1, msg='该用户暂无简历')

    ResumeQualityResult.objects.filter(resume=resume).delete()
    trigger_resume_quality_async(resume.id, force=True)
    return APIResponse(code=0, msg='已重新触发简历质量评估')