"""AI 求职接口：触发、最近一次任务进度/结果查询、资格校验。仅求职者可用。

每个求职者只保留最近一次任务；不提供历史列表，也不保存中间过程日志。
"""
import sys
import threading
import uuid
from pathlib import Path

from django.utils import timezone
from rest_framework.decorators import api_view, authentication_classes

from ats import utils
from ats.auth.token_auth import TokenAuthentication
from ats.handler import APIResponse
from ats.models import AiJdLatest, JobSeeker, Resume

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'agent'))
from ai_search_jd_engine import run_ai_search_jd_pipeline


def _create_task(user):
    """覆盖该用户上一次任务，只保留最近一次。"""
    task_id = uuid.uuid4().hex
    AiJdLatest.objects.update_or_create(
        user=user,
        defaults={
            'task_id': task_id,
            'status': 'queued',
            'progress': 0,
            'stage': '',
            'stage_tip': '任务已排队，即将开始…',
            'degrade_reason': '',
            'error_msg': '',
            'results': [],
        },
    )
    return task_id


def _update_task(user_id, task_id, **fields):
    AiJdLatest.objects.filter(user_id=user_id, task_id=task_id).update(
        **fields, update_time=timezone.now()
    )


def _task_reporter(user_id, task_id):
    def report(**fields):
        _update_task(user_id, task_id, **fields)
    return report


def _ai_seeker(request):
    """按 TOKEN 头定位求职者；HR token 返回 None。"""
    token = request.META.get('HTTP_TOKEN', '')
    if not token:
        return None
    return JobSeeker.objects.filter(token=token).first()


def _normalize_results(results):
    """兼容历史任务里的 job_* 字段，统一输出 jd_* 给前端。"""
    normalized = []
    for item in results or []:
        if not isinstance(item, dict):
            continue
        normalized.append({
            'id': item.get('id'),
            'jd': item.get('jd') or item.get('job'),
            'jd_title': item.get('jd_title') or item.get('job_title') or '',
            'jd_salary': item.get('jd_salary') or item.get('job_salary') or '',
            'jd_location': item.get('jd_location') or item.get('job_location') or '',
            'match_score': item.get('match_score') or 0,
            'match_reason': item.get('match_reason') or '',
        })
    return normalized


def _ai_reject(reason='请先登录求职者账号'):
    return APIResponse(code=1, msg=reason)


def _ai_resume_ready(user):
    resume = Resume.objects.filter(user=user).first()
    if not resume:
        return None, '请完善简历和求职意向'
    if not (resume.expect_jd or '').strip() and not (resume.intention_city or '').strip() \
            and not (resume.expect_salary or '').strip():
        return None, '请完善简历和求职意向'
    return resume, None


@api_view(['GET'])
@authentication_classes([TokenAuthentication])
def trigger(request):
    user = _ai_seeker(request)
    if not user:
        return _ai_reject('该功能是求职者专属，请使用求职者账号')
    _, err = _ai_resume_ready(user)
    if err:
        return APIResponse(code=1, msg=err)

    task_id = _create_task(user)
    report = _task_reporter(user.id, task_id)

    def run():
        try:
            run_ai_search_jd_pipeline(user, report)
        except Exception as exc:
            utils.log_error(request, 'AI求职任务失败:' + str(exc))
            report(status='failed', error_msg=str(exc),
                   stage_tip='生成失败，请重试或完善简历后再次尝试')

    threading.Thread(target=run, daemon=True, name=f'ai-search-jd-{task_id}').start()
    return APIResponse(code=0, msg='已触发AI求职', data={'task_id': task_id})


@api_view(['GET'])
@authentication_classes([TokenAuthentication])
def task_detail(request):
    user = _ai_seeker(request)
    if not user:
        return _ai_reject('该功能是求职者专属，请使用求职者账号')
    task = AiJdLatest.objects.filter(user=user).first()
    if not task:
        return APIResponse(code=0, msg='查询成功', data=None)
    return APIResponse(code=0, msg='查询成功', data={
        'status': task.status,
        'progress': task.progress,
        'stage': task.stage,
        'stage_tip': task.stage_tip,
        'degrade_reason': task.degrade_reason,
        'error_msg': task.error_msg,
        'results': _normalize_results(task.results),
    })


@api_view(['GET'])
@authentication_classes([TokenAuthentication])
def check_eligibility(request):
    user = _ai_seeker(request)
    if not user:
        return _ai_reject('该功能是求职者专属，请使用求职者账号')
    resume, err = _ai_resume_ready(user)
    return APIResponse(code=0, data={'eligible': resume is not None, 'reason': err or ''})
