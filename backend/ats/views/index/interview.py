"""面试流程接口：HR 侧 / 面试官侧 / 候选人侧。

鉴权从 TOKEN 请求头解析当前身份，配合资源归属校验（系统无全局后端鉴权）。
"""
from datetime import timedelta
from rest_framework.decorators import api_view
from django.db import transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from ats.handler import APIResponse
from ats.interview_service import (
    TransitionDenied, advance_round, create_round,
)
from ats.models import (
    JobSeeker, Submit, InterviewRound, InterviewEvent, InterviewTransition, User,
)
from ats.serializers import (
    InterviewRoundSerializer, InterviewRoundCandidateSerializer,
    InterviewEventSerializer, InterviewTransitionSerializer,
)


def _current_hr(request):
    """HR/面试官：从 TOKEN 解析前台企业用户（role='2'）。"""
    token = request.META.get('HTTP_TOKEN', '')
    if not token:
        return None
    return User.objects.filter(token=token, role='2').first()


def _current_interviewer(request):
    """面试官身份：支持前台 TOKEN（role='2'）或后台 ADMINTOKEN（管理员）。"""
    user = _current_hr(request)
    if user is not None:
        return user
    admin_token = request.META.get('HTTP_ADMINTOKEN', '')
    if admin_token:
        return User.objects.filter(admin_token=admin_token, role__in=['1', '3']).first()
    return None


def _current_admin(request):
    """管理员：从 ADMINTOKEN 解析（role in 1/3）。"""
    token = request.META.get('HTTP_ADMINTOKEN', '')
    if not token:
        return None
    return User.objects.filter(admin_token=token, role__in=['1', '3']).first()


def _current_seeker(request):
    """候选人：从 TOKEN 解析 JobSeeker。"""
    token = request.META.get('HTTP_TOKEN', '')
    if not token:
        return None
    return JobSeeker.objects.filter(token=token).first()


def _hr_owns_submit(hr, submit):
    """HR 只能操作归属自己或所属公司的投递。"""
    if hr is None or submit is None:
        return False
    if submit.jd_id and submit.jd.user_id == hr.pk:
        return True
    if submit.company_id and hr.company_id == submit.company_id:
        return True
    return False


def _next_round_no(submit):
    return (InterviewRound.objects.filter(submit=submit).count() or 0) + 1


# ---------------- HR 侧 ----------------

@api_view(['POST'])
def create_round_api(request):
    """HR 为投递安排面试轮次。"""
    hr = _current_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='请先登录企业账号')
    submit_id = request.data.get('submit_id')
    submit = Submit.objects.filter(pk=submit_id).first()
    if submit is None:
        return APIResponse(code=1, msg='投递记录不存在')
    if not _hr_owns_submit(hr, submit):
        return APIResponse(code=1, msg='无权操作该投递')

    interviewer_id = request.data.get('interviewer_id')
    interviewer = User.objects.filter(pk=interviewer_id).first() if interviewer_id else None
    if interviewer is None:
        return APIResponse(code=1, msg='请选择面试官')

    scheduled_raw = request.data.get('scheduled_time')
    scheduled_dt = parse_datetime(scheduled_raw) if scheduled_raw else None
    if scheduled_raw and scheduled_dt is None:
        return APIResponse(code=1, msg='面试时间格式不正确')

    try:
        round_obj = create_round(
            submit=submit, company=submit.company,
            round_no=_next_round_no(submit), interviewer=interviewer,
            scheduled_time=scheduled_dt,
            interview_form=request.data.get('interview_form') or 'video',
            location=request.data.get('location') or '',
            operator=hr,
        )
    except Exception as exc:
        return APIResponse(code=1, msg=f'创建面试轮次失败：{exc}')

    # 生成邀约通知（失败不影响流程）
    try:
        from ats.notification_service import notify_interview_invite
        notify_interview_invite(round_obj)
    except Exception:
        pass

    # 若指定了面试时间，生成定时提醒（面试前 1 小时），交给 notice_scheduler 投递
    if round_obj.scheduled_time:
        try:
            from ats.models import SystemNotice
            remind_time = round_obj.scheduled_time - timedelta(hours=1)
            if remind_time > timezone.now():
                jd_title = getattr(getattr(submit, 'jd', None), 'title', None) or '岗位'
                SystemNotice.objects.get_or_create(
                    recipient=hr,
                    biz_key=f'interview:{round_obj.pk}:remind',
                    defaults={
                        'title': '面试提醒',
                        'content': f'您安排的「{jd_title}」第 {round_obj.round_no} 轮面试即将开始，请准时参加。',
                        'source': 'hr',
                        'send_time': remind_time,
                        'is_pending': True,
                    },
                )
        except Exception:
            pass

    return APIResponse(code=0, msg='创建成功', data=InterviewRoundSerializer(round_obj).data)


@api_view(['POST'])
def advance_api(request):
    """推进面试状态。HR 可标记已面试/结果；面试官可标记已面试、录入结果。"""
    user = _current_interviewer(request)
    round_id = request.data.get('round_id')
    to_status = request.data.get('to_status')
    confirmed = bool(request.data.get('confirmed', False))
    note = request.data.get('note') or None
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')

    # 判断操作者角色
    actor_type = None
    operator = None
    if user is not None:
        if round_obj.interviewer_id == user.pk:
            actor_type = 'interviewer'
        elif _hr_owns_submit(user, round_obj.submit):
            actor_type = 'hr'
        operator = user
    if actor_type is None:
        return APIResponse(code=1, msg='无权操作该面试轮次')

    try:
        updated = advance_round(round_obj, to_status, actor_type, operator,
                                confirmed=confirmed, note=note)
    except TransitionDenied as exc:
        return APIResponse(code=1, msg=exc.message)
    except Exception as exc:
        return APIResponse(code=1, msg=f'状态推进失败：{exc}')
    return APIResponse(code=0, msg='更新成功', data=InterviewRoundSerializer(updated).data)


@api_view(['POST'])
def update_round_api(request):
    """HR 修改未开始的面试轮次信息（面试官/时间/形式/地点）。"""
    hr = _current_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='请先登录企业账号')
    round_id = request.data.get('round_id')
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')
    if not _hr_owns_submit(hr, round_obj.submit):
        return APIResponse(code=1, msg='无权操作该面试轮次')
    if round_obj.status not in ('INVITED', 'ACCEPTED'):
        return APIResponse(code=1, msg='面试已进行或结束，不可再修改')

    interviewer_id = request.data.get('interviewer_id')
    if interviewer_id:
        interviewer = User.objects.filter(pk=interviewer_id).first()
        if interviewer is None:
            return APIResponse(code=1, msg='面试官不存在')
        round_obj.interviewer = interviewer

    scheduled_raw = request.data.get('scheduled_time')
    if scheduled_raw:
        scheduled_dt = parse_datetime(scheduled_raw)
        if scheduled_dt is None:
            return APIResponse(code=1, msg='面试时间格式不正确')
        round_obj.scheduled_time = scheduled_dt

    if 'interview_form' in request.data:
        round_obj.interview_form = request.data.get('interview_form') or 'video'
    if 'location' in request.data:
        round_obj.location = request.data.get('location') or ''

    round_obj.save()
    InterviewEvent.objects.create(
        round=round_obj, from_status=round_obj.status, to_status=round_obj.status,
        actor_type='hr', operator_type='user', operator_id=hr.pk,
        note='HR 修改面试安排',
    )
    return APIResponse(code=0, msg='修改成功', data=InterviewRoundSerializer(round_obj).data)


@api_view(['POST'])
def cancel_round_api(request):
    """HR 取消面试轮次（置为 CANCELLED 终态，写入历史）。"""
    hr = _current_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='请先登录企业账号')
    round_id = request.data.get('round_id')
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')
    if not _hr_owns_submit(hr, round_obj.submit):
        return APIResponse(code=1, msg='无权操作该面试轮次')
    if round_obj.status in ('EVALUATED', 'PASSED', 'REJECTED', 'CANCELLED'):
        return APIResponse(code=1, msg='该面试已结束，无法取消')

    try:
        updated = advance_round(round_obj, 'CANCELLED', 'hr', hr, note='HR 取消面试')
    except TransitionDenied as exc:
        # 若未配置 CANCELLED 规则（白名单模式），仍允许取消：直接更新并记录
        InterviewEvent.objects.create(
            round=round_obj, from_status=round_obj.status, to_status='CANCELLED',
            actor_type='hr', operator_type='user', operator_id=hr.pk,
            note='HR 取消面试（无配置规则，直接取消）',
        )
        round_obj.status = 'CANCELLED'
        round_obj.save(update_fields=['status', 'update_time'])
        updated = round_obj
    return APIResponse(code=0, msg='已取消面试', data=InterviewRoundSerializer(updated).data)


@api_view(['GET'])
def list_by_submit_api(request):
    """HR/面试官查看某投递的全部轮次。"""
    token = request.META.get('HTTP_TOKEN', '')
    user = User.objects.filter(token=token, role='2').first() if token else None
    submit_id = request.GET.get('submit_id')
    submit = Submit.objects.filter(pk=submit_id).first()
    if submit is None:
        return APIResponse(code=1, msg='投递记录不存在')
    if user is None or not (
        _hr_owns_submit(user, submit)
        or InterviewRound.objects.filter(submit=submit, interviewer=user).exists()
    ):
        return APIResponse(code=1, msg='无权查看')
    rounds = InterviewRound.objects.filter(submit=submit).order_by('round_no')
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewRoundSerializer(rounds, many=True).data)


@api_view(['GET'])
def list_company_rounds_api(request):
    """HR 视角：直接列出当前用户所属公司的全部面试轮次（按时间倒序）。"""
    hr = _current_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='请先登录企业账号')
    if hr.company_id is None:
        return APIResponse(code=1, msg='当前账号未绑定公司')
    rounds = InterviewRound.objects.filter(
        company=hr.company,
    ).select_related('submit', 'submit__jd', 'submit__user', 'interviewer').order_by('-create_time')
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewRoundSerializer(rounds, many=True).data)


@api_view(['GET'])
def timeline_api(request):
    """查看某轮次的流转历史时间线。"""
    round_id = request.GET.get('round_id')
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')
    events = InterviewEvent.objects.filter(round=round_obj).order_by('create_time', 'id')
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewEventSerializer(events, many=True).data)


# ---------------- 面试官侧 ----------------

@api_view(['GET'])
def interviewer_list_api(request):
    """当前 HR 所在公司可担任面试官的用户列表。"""
    hr = _current_hr(request)
    if hr is None:
        return APIResponse(code=1, msg='请先登录企业账号')
    qs = User.objects.filter(company=hr.company, jd_role='1')
    return APIResponse(code=0, msg='查询成功', data=[
        {'id': u.pk, 'name': u.nickname or u.username} for u in qs
    ])


@api_view(['GET'])
def my_pending_api(request):
    """面试官查看分配给自己的待处理轮次。"""
    interviewer = _current_interviewer(request)
    if interviewer is None:
        return APIResponse(code=1, msg='请先登录')
    rounds = InterviewRound.objects.filter(
        interviewer=interviewer,
    ).exclude(status__in=['EVALUATED', 'PASSED', 'REJECTED']).order_by('scheduled_time', 'id')
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewRoundSerializer(rounds, many=True).data)


@api_view(['POST'])
def submit_result_api(request):
    """面试官录入面试意见、评级与是否通过（仅本轮面试官）。"""
    interviewer = _current_interviewer(request)
    if interviewer is None:
        return APIResponse(code=1, msg='请先登录')
    round_id = request.data.get('round_id')
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')
    if round_obj.interviewer_id != interviewer.pk:
        return APIResponse(code=1, msg='仅本轮面试官可录入面试意见')

    comment = request.data.get('comment')
    rating = request.data.get('rating')
    passed = request.data.get('passed')
    if passed is None or rating not in ('high', 'mid', 'low'):
        return APIResponse(code=1, msg='请填写评级与是否通过')

    try:
        updated = advance_round(round_obj, 'EVALUATED', 'interviewer', interviewer,
                                note='面试官提交面试结果')
    except TransitionDenied as exc:
        return APIResponse(code=1, msg=exc.message)
    # 状态推进成功后写入意见与评级，保证失败时不污染数据
    updated.comment = comment or ''
    updated.rating = rating
    updated.passed = bool(passed)
    updated.save(update_fields=['comment', 'rating', 'passed', 'update_time'])
    return APIResponse(code=0, msg='提交成功', data=InterviewRoundSerializer(updated).data)


# ---------------- 候选人侧 ----------------

@api_view(['POST'])
def respond_api(request):
    """候选人接受邀约。"""
    seeker = _current_seeker(request)
    if seeker is None:
        return APIResponse(code=1, msg='请先登录')
    round_id = request.data.get('round_id')
    round_obj = InterviewRound.objects.filter(pk=round_id).first()
    if round_obj is None:
        return APIResponse(code=1, msg='面试轮次不存在')
    if round_obj.submit is None or round_obj.submit.user_id != seeker.pk:
        return APIResponse(code=1, msg='无权操作该面试轮次')
    try:
        updated = advance_round(round_obj, 'ACCEPTED', 'candidate', seeker,
                                note='候选人在线接受邀约')
    except TransitionDenied as exc:
        return APIResponse(code=1, msg=exc.message)
    # 记录接受来源
    InterviewRound.objects.filter(pk=updated.pk).update(accept_source='candidate')
    updated.accept_source = 'candidate'
    return APIResponse(code=0, msg='已接受邀约',
                       data=InterviewRoundCandidateSerializer(updated).data)


@api_view(['GET'])
def my_status_api(request):
    """候选人查看本人投递的面试状态（最小化字段）。"""
    seeker = _current_seeker(request)
    if seeker is None:
        return APIResponse(code=1, msg='请先登录')
    rounds = InterviewRound.objects.filter(submit__user=seeker).order_by('submit_id', 'round_no')
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewRoundCandidateSerializer(rounds, many=True).data)


# ---------------- 后台规则配置 ----------------

@api_view(['GET'])
def transition_list_api(request):
    """管理员按公司查询流转规则。"""
    if _current_admin(request) is None:
        return APIResponse(code=1, msg='无权限')
    company_id = request.GET.get('company_id')
    qs = InterviewTransition.objects.all()
    if company_id:
        qs = qs.filter(company_id=company_id)
    return APIResponse(code=0, msg='查询成功',
                       data=InterviewTransitionSerializer(qs, many=True).data)


@api_view(['POST'])
def transition_create_api(request):
    if _current_admin(request) is None:
        return APIResponse(code=1, msg='无权限')
    serializer = InterviewTransitionSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    return APIResponse(code=1, msg='创建失败', data=serializer.errors)


@api_view(['POST'])
def transition_update_api(request):
    if _current_admin(request) is None:
        return APIResponse(code=1, msg='无权限')
    rule = InterviewTransition.objects.filter(pk=request.GET.get('id')).first()
    if rule is None:
        return APIResponse(code=1, msg='规则不存在')
    serializer = InterviewTransitionSerializer(rule, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return APIResponse(code=0, msg='更新成功', data=serializer.data)
    return APIResponse(code=1, msg='更新失败', data=serializer.errors)


@api_view(['POST'])
def transition_delete_api(request):
    if _current_admin(request) is None:
        return APIResponse(code=1, msg='无权限')
    ids = request.GET.get('ids')
    if not ids:
        return APIResponse(code=1, msg='缺少 ids')
    InterviewTransition.objects.filter(id__in=ids.split(',')).delete()
    return APIResponse(code=0, msg='删除成功')


@api_view(['POST'])
def transition_apply_template_api(request):
    """一键套用规则模板：替换指定公司的全部流转规则（事务保证原子性）。"""
    if _current_admin(request) is None:
        return APIResponse(code=1, msg='无权限')
    company_id = request.data.get('company_id')
    rules = request.data.get('rules', [])
    if not company_id:
        return APIResponse(code=1, msg='缺少公司')
    if not isinstance(rules, list):
        return APIResponse(code=1, msg='规则格式不正确')

    # 校验状态值合法
    allowed = {'INVITED', 'ACCEPTED', 'INTERVIEWED', 'EVALUATED', 'PASSED', 'REJECTED'}
    for r in rules:
        if r.get('from_status') not in allowed or r.get('to_status') not in allowed:
            return APIResponse(code=1, msg='模板包含非法状态值')
        if r.get('enforce') not in ('hard', 'soft'):
            return APIResponse(code=1, msg='模板包含非法约束类型')

    with transaction.atomic():
        InterviewTransition.objects.filter(company_id=company_id).delete()
        for i, r in enumerate(rules):
            InterviewTransition.objects.create(
                company_id=company_id,
                from_status=r['from_status'],
                to_status=r['to_status'],
                action_label=r.get('action_label', ''),
                enforce=r.get('enforce', 'hard'),
                actor_types=r.get('actor_types', []),
                require_confirm=bool(r.get('require_confirm', False)),
                sort_order=int(r.get('sort_order', i * 10)),
            )
    return APIResponse(code=0, msg=f'已套用模板，共 {len(rules)} 条规则')
