"""招聘通知服务：按 HR 的订阅偏好生成定向站内通知。

订阅偏好保存在 User.resume_push_mode（all / high / off，默认 off）：
- all  ：投递发生时立即通知
- high ：AI 人岗匹配完成且达到高度匹配阈值后通知
- off  ：不通知
"""
import logging

logger = logging.getLogger('notification_service')

# AI 匹配分为 1-5 制，>=3 等价于百分比 >=60%
HIGH_MATCH_SCORE = 3.0
MODE_OFF = 'off'
MODE_ALL = 'all'
MODE_HIGH = 'high'


def _applicant_name(submit):
    """取投递人姓名，简历姓名优先，其次昵称/账号。"""
    resume = getattr(submit, 'resume', None)
    if resume and getattr(resume, 'name', None):
        return resume.name
    seeker = getattr(submit, 'user', None)
    if seeker:
        return getattr(seeker, 'nickname', None) or getattr(seeker, 'username', None) or '求职者'
    return '求职者'


def _target_hrs(submit):
    """定位通知接收人：优先岗位发布者，否则回退为公司下的 HR 用户。"""
    from ats.models import User

    jd = getattr(submit, 'jd', None)
    if jd is not None and getattr(jd, 'user_id', None):
        hr = jd.user
        return [hr] if hr else []

    company = getattr(submit, 'company', None) or (jd.company if jd is not None else None)
    if company is None:
        return []
    return list(User.objects.filter(company=company, jd_role='1'))


def _deliver(hr, submit, biz_key, title, content):
    """写入定向通知，按 biz_key 去重，失败不影响招聘主流程。"""
    from ats.models import SystemNotice

    try:
        SystemNotice.objects.get_or_create(
            recipient=hr,
            biz_key=biz_key,
            defaults={'title': title, 'content': content, 'source': 'hr'},
        )
    except Exception as exc:
        logger.exception('生成投递通知失败(submit=%s, user=%s): %s', submit.pk, hr.pk, exc)


def notify_new_application(submit):
    """投递创建后：偏好为「全部」的 HR 立即收到通知。"""
    for hr in _target_hrs(submit):
        if getattr(hr, 'resume_push_mode', MODE_OFF) != MODE_ALL:
            continue
        jd_title = getattr(getattr(submit, 'jd', None), 'title', None) or '岗位'
        _deliver(
            hr,
            submit,
            f'submit:{submit.pk}:new',
            '收到新的简历投递',
            f'您发布的岗位「{jd_title}」收到 {_applicant_name(submit)} 的一份新简历投递，请及时处理。',
        )


def notify_interview_invite(round_obj):
    """面试邀约：候选人对应账号收到一条站内通知（按 biz_key 去重）。"""
    from ats.models import SystemNotice, User

    submit = getattr(round_obj, 'submit', None)
    seeker = getattr(submit, 'user', None) if submit else None
    if seeker is None:
        return
    # 求职者以 JobSeeker 存储；站内通知 recipient 指向 User（按手机号/邮箱匹配同名账号，若无则跳过）
    account = None
    if getattr(seeker, 'mobile', None):
        account = User.objects.filter(mobile=seeker.mobile).first()
    if account is None and getattr(seeker, 'email', None):
        account = User.objects.filter(email=seeker.email).first()
    if account is None:
        logger.info('面试邀约跳过：候选人 %s 无对应站内账号', seeker.pk)
        return

    jd_title = getattr(getattr(submit, 'jd', None), 'title', None) or '岗位'
    try:
        SystemNotice.objects.get_or_create(
            recipient=account,
            biz_key=f'interview:{round_obj.pk}:invite',
            defaults={
                'title': '面试邀约',
                'content': f'您投递的「{jd_title}」岗位邀请您参加第 {round_obj.round_no} 轮面试，请及时查看并确认。',
                'source': 'user',
            },
        )
    except Exception as exc:
        logger.exception('生成面试邀约通知失败(round=%s): %s', round_obj.pk, exc)


def notify_high_match(submit, overall_score):
    """匹配完成后：偏好为「仅通知高度匹配的简历」且分数达标的 HR 收到通知。"""
    try:
        score = float(overall_score or 0)
    except (TypeError, ValueError):
        score = 0
    if score < HIGH_MATCH_SCORE:
        return

    for hr in _target_hrs(submit):
        if getattr(hr, 'resume_push_mode', MODE_OFF) != MODE_HIGH:
            continue
        jd_title = getattr(getattr(submit, 'jd', None), 'title', None) or '岗位'
        percent = round(score / 5 * 100)
        _deliver(
            hr,
            submit,
            f'submit:{submit.pk}:high',
            '收到高匹配度简历',
            f'您发布的岗位「{jd_title}」收到 {_applicant_name(submit)} 的简历，AI 匹配度 {percent}%，建议优先查看。',
        )
