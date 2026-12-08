"""面试流程核心服务：流转规则校验、状态推进、历史写入、投递层同步。

规则与事实分离：InterviewTransition 是可配置的规则表，InterviewEvent 是每次状态变更
写入的不可变历史。所有状态推进都必须经过 advance_round，禁止直接修改 round.status。
"""
import logging
from django.db import transaction
from django.utils import timezone

from ats.models import (
    InterviewTransition, InterviewRound, InterviewEvent, Label, Submit,
)

logger = logging.getLogger('interview_service')

# 投递层状态标签标题
STATUS_INTERVIEWED = '已面试'
STATUS_REJECTED = '已淘汰'


class TransitionDenied(Exception):
    """硬校验拒绝或参数不合法时抛出。"""

    def __init__(self, message, code=1):
        super().__init__(message)
        self.message = message
        self.code = code


def _status_label(title):
    return Label.objects.filter(title=title, type='status').first()


def validate_transition(round_obj, from_status, to_status, actor_type, confirmed=False):
    """校验一次状态跳转是否合法。

    返回 (allowed, rule, note):
      - allowed: 是否允许推进
      - rule: 命中的规则对象（可能 None）
      - note: 历史备注（软约束越界时标记）

    规则为 hard 且无匹配 -> 抛 TransitionDenied。
    规则为 soft 且无匹配 -> 放行并在 note 标记越界。
    require_confirm 规则仅对 hr 角色生效（候选人在线接受无需勾选）。
    """
    company_id = round_obj.company_id
    rules = InterviewTransition.objects.filter(
        company_id=company_id, from_status=from_status, to_status=to_status,
    ).order_by('sort_order', 'id')

    # 在规则集中优先找匹配 actor_type 的规则
    matched = None
    for rule in rules:
        actors = rule.actor_types or []
        if not actors or actor_type in actors:
            matched = rule
            break

    if matched is None:
        # 公司已配置规则集 -> 白名单模式：未定义的跳转一律拒绝
        # 完全无规则的公司按软约束放行（见 design.md Risks: 规则配置空集）
        if InterviewTransition.objects.filter(company_id=company_id).exists():
            raise TransitionDenied('该状态跳转未被公司规则允许')
        return True, None, '无规则配置，按软约束放行'

    if matched.require_confirm and actor_type == 'hr' and not confirmed:
        raise TransitionDenied('请先确认已与候选人沟通')

    note = ''
    if matched.enforce == 'soft':
        note = '软约束规则跳转'
    return True, matched, note


def write_event(round_obj, from_status, to_status, actor_type, operator, note=None):
    """写入一条流转历史。"""
    return InterviewEvent.objects.create(
        round=round_obj,
        from_status=from_status,
        to_status=to_status,
        operator_type=type(operator).__name__ if operator is not None else None,
        operator_id=getattr(operator, 'pk', None),
        actor_type=actor_type,
        note=note or '',
    )


def sync_submit_status(round_obj, to_status):
    """轮次推进时同步投递层状态（不影响无面试的历史投递）。"""
    submit = round_obj.submit
    if submit is None:
        return
    if to_status == 'INTERVIEWED':
        label = _status_label(STATUS_INTERVIEWED)
    elif to_status == 'REJECTED':
        label = _status_label(STATUS_REJECTED)
    else:
        return
    if label is not None and submit.resume_status_id != label.pk:
        Submit.objects.filter(pk=submit.pk).update(resume_status=label)


def advance_round(round_obj, to_status, actor_type, operator, confirmed=False, note=None):
    """推进轮次状态：校验规则 -> 乐观锁更新 -> 写历史 -> 同步投递层。

    :param round_obj: InterviewRound 实例
    :param to_status: 目标状态
    :param actor_type: hr / interviewer / candidate
    :param operator: 操作人（User 或 JobSeeker 实例）
    :param confirmed: HR 是否已与候选人确认（require_confirm 规则用）
    :param note: 附加历史备注
    :return: 更新后的 InterviewRound
    """
    with transaction.atomic():
        # 行锁读取最新状态，避免并发跳转产生乱序历史
        locked = InterviewRound.objects.select_for_update().get(pk=round_obj.pk)
        from_status = locked.status
        if from_status == to_status:
            raise TransitionDenied('状态未发生变化')

        allowed, rule, auto_note = validate_transition(
            locked, from_status, to_status, actor_type, confirmed,
        )
        if not allowed:
            raise TransitionDenied('状态跳转未被允许')

        now = timezone.now()
        updated = InterviewRound.objects.filter(
            pk=locked.pk, update_time=locked.update_time,
        ).update(status=to_status, update_time=now)
        if updated == 0:
            raise TransitionDenied('状态已被其他操作更新，请重试')

        final_note = '; '.join(n for n in (auto_note, note) if n)
        write_event(locked, from_status, to_status, actor_type, operator, final_note)
        sync_submit_status(locked, to_status)

        locked.status = to_status
        locked.update_time = now
        return locked


# 终态：这些状态视为一轮面试已结束，可以安排下一轮
TERMINAL_STATUSES = {'EVALUATED', 'PASSED', 'REJECTED', 'CANCELLED'}


def create_round(submit, company, round_no, interviewer, scheduled_time,
                 interview_form, location, operator):
    """创建面试轮次并写入初始事件（进入 INVITED）。

    约束：若存在未结束的轮次（状态不在 TERMINAL_STATUSES），拒绝安排新一轮。
    """
    with transaction.atomic():
        # 同一投递下若有进行中的轮次，禁止安排新一轮
        active = InterviewRound.objects.filter(
            submit=submit,
        ).exclude(status__in=TERMINAL_STATUSES).order_by('-round_no').first()
        if active:
            raise TransitionDenied(
                f'第 {active.round_no} 轮面试尚未结束（当前状态：{active.status}），请先完成或取消后再安排下一轮'
            )
        round_obj = InterviewRound.objects.create(
            submit=submit, company=company, round_no=round_no,
            interviewer=interviewer, scheduled_time=scheduled_time,
            interview_form=interview_form or 'video', location=location,
            status='INVITED',
        )
        write_event(round_obj, None, 'INVITED', 'hr', operator, 'HR 创建面试轮次')
        return round_obj
