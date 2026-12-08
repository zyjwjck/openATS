# Create your views here.
from django.db.models import Q
from rest_framework.decorators import api_view

from ats import utils
from ats.handler import APIResponse
from ats.models import Communication, Label, Submit
from ats.serializers import SubmitSerializer, PENDING_STATUS_TITLE

RESUME_MESSAGE = '[已发送简历]'


def _pending_status():
    """获取「待筛选」状态标签（简历处理状态的默认值）"""
    return Label.objects.filter(type='status', title=PENDING_STATUS_TITLE).first()


def _sync_hr_chat(submit):
    """投递成功后写入对应岗位 HR 的会话，与聊天区「发送简历」保持一致。

    同一求职者对同一岗位只保留一条简历消息，避免重复投递刷屏。
    """
    if not submit.user_id or not submit.jd_id or not submit.company_id:
        return
    exists = Communication.objects.filter(
        user_id=submit.user_id,
        jd_id=submit.jd_id,
        company_id=submit.company_id,
        sender_type='0',
        is_resume=True,
    ).exists()
    if exists:
        return
    Communication.objects.create(
        user_id=submit.user_id,
        jd_id=submit.jd_id,
        company_id=submit.company_id,
        sender_type='0',
        content=RESUME_MESSAGE,
        is_resume=True,
    )


@api_view(['GET'])
def list_user_submit_api(request):
    if request.method == 'GET':
        userId = request.GET.get("userId", None)
        if userId is None:
            return APIResponse(code=1, msg='userId不能为空')

        submits = Submit.objects.filter(user=userId).select_related('jd', 'company').order_by('-create_time')
        serializer = SubmitSerializer(submits, many=True)
        return APIResponse(code=0, msg='查询成功', data=serializer.data)


@api_view(['GET'])
def list_received_resume_api(request):
    """HR 端「收到的简历」列表：按公司筛选投递记录，支持按简历关键字/处理状态检索"""
    if request.method == 'GET':
        companyId = request.GET.get("companyId", None)
        if companyId is None:
            return APIResponse(code=1, msg='companyId不能为空')

        jd_id = request.GET.get("jd_id", "").strip()
        title = request.GET.get("title", "").strip()
        resume_keyword = request.GET.get("resume_keyword", "").strip()
        resume_status = request.GET.get("resume_status", "").strip()
        match_level_raw = request.GET.get("match_level", "").strip()
        favorite = request.GET.get("favorite", "").strip()

        submits = Submit.objects.filter(company=companyId).select_related('jd', 'resume', 'user', 'resume_status', 'match_result')
        if favorite == '1':
            submits = submits.filter(favorited=True)
        if jd_id:
            try:
                submits = submits.filter(jd_id=int(jd_id))
            except (TypeError, ValueError):
                pass
        if title:
            submits = submits.filter(jd__title__icontains=title)
        if resume_status:
            if resume_status == '0':  # 未处理（等同于待筛选）
                submits = submits.filter(resume_status__isnull=True)
            else:
                pending = _pending_status()
                if pending and str(pending.id) == str(resume_status):
                    # 「待筛选」= 空状态 + 显式待筛选
                    submits = submits.filter(Q(resume_status__isnull=True) | Q(resume_status=pending))
                else:
                    submits = submits.filter(resume_status__id=resume_status)
        if resume_keyword:
            # 按简历详情字段检索（姓名/性别/学历/学校/邮箱/手机/意向城市/期望岗位/期望薪酬）
            submits = submits.filter(
                Q(resume__name__icontains=resume_keyword) |
                Q(resume__sex__icontains=resume_keyword) |
                Q(resume__education__icontains=resume_keyword) |
                Q(resume__school__icontains=resume_keyword) |
                Q(resume__email__icontains=resume_keyword) |
                Q(resume__mobile__icontains=resume_keyword) |
                Q(resume__intention_city__icontains=resume_keyword) |
                Q(resume__expect_jd__icontains=resume_keyword) |
                Q(resume__expect_salary__icontains=resume_keyword)
            )
        submits = submits.order_by('-create_time')
        serializer = SubmitSerializer(submits, many=True)
        data = list(serializer.data)

        # AI 匹配等级筛选：high >= 80，mid 60~79，low < 60
        level_ranges = {
            'high': (80, None),
            'mid': (60, 80),
            'low': (None, 60),
        }
        if match_level_raw in level_ranges:
            low, high = level_ranges[match_level_raw]
            filtered = []
            for item in data:
                score = float(item.get('match_score') or 0)
                if low is not None and score < low:
                    continue
                if high is not None and score >= high:
                    continue
                filtered.append(item)
            data = filtered

        return APIResponse(code=0, msg='查询成功', data=data)


@api_view(['POST'])
def toggle_favorite(request):
    """HR 收藏 / 取消收藏收到的简历（以投递记录为单位）。"""
    submit_id = request.data.get('id', request.GET.get('id', None))
    if submit_id in (None, ''):
        return APIResponse(code=1, msg='id不能为空')
    try:
        submit = Submit.objects.get(pk=submit_id)
    except Submit.DoesNotExist:
        return APIResponse(code=1, msg='投递记录不存在')
    submit.favorited = not submit.favorited
    submit.save(update_fields=['favorited'])
    action = '收藏成功' if submit.favorited else '已取消收藏'
    return APIResponse(code=0, msg=action, data={'id': submit.id, 'favorited': submit.favorited})


@api_view(['POST'])
def create(request):
    data = request.data.copy()
    # 未指定处理状态时，默认为「待筛选」
    if not data.get('resume_status'):
        pending = _pending_status()
        if pending:
            data['resume_status'] = pending.id

    serializer = SubmitSerializer(data=data)
    if serializer.is_valid():
        submit = serializer.save()
        # 投递即向岗位所属公司的 HR 会话写入一条简历消息
        try:
            _sync_hr_chat(submit)
        except Exception as e:
            print(f'同步 HR 聊天记录失败: {e}')
        # 按 HR 订阅偏好生成投递通知（全部模式），失败不影响投递
        try:
            from ats.notification_service import notify_new_application
            notify_new_application(submit)
        except Exception as e:
            print(f'生成投递通知失败: {e}')
        # 投递成功后异步触发人岗匹配分析（简历 vs 岗位），不阻塞接口
        try:
            from ats.resume_jd_match_service import trigger_resume_jd_match_async
            trigger_resume_jd_match_async(submit.id)
        except Exception as e:
            print(f'触发人岗匹配分析失败: {e}')
        return APIResponse(code=0, msg='创建成功', data=serializer.data)
    else:
        print(serializer.errors)
        utils.log_error(request, '参数错误')

    return APIResponse(code=1, msg='创建失败')


@api_view(['POST'])
def update_status(request):
    """更新某条投递的简历处理状态"""
    pk = request.GET.get('id', -1)
    status_id = request.GET.get('resume_status', None)

    try:
        submit = Submit.objects.get(pk=pk)
    except Submit.DoesNotExist:
        return APIResponse(code=1, msg='对象不存在')

    if status_id in (None, '', '0'):
        # 清空状态等同于「待筛选」（而非留空）
        pending = _pending_status()
        submit.resume_status = pending
    else:
        try:
            status = Label.objects.get(pk=status_id, type='status')
        except Label.DoesNotExist:
            return APIResponse(code=1, msg='状态不存在')
        submit.resume_status = status

    submit.save()
    serializer = SubmitSerializer(submit)
    return APIResponse(code=0, msg='更新成功', data=serializer.data)


@api_view(['POST'])
def batch_update_status(request):
    """批量更新投递记录的简历处理状态。"""
    raw_ids = request.data.get('ids', request.GET.get('ids', ''))
    if isinstance(raw_ids, str):
        ids = [item.strip() for item in raw_ids.split(',') if item.strip()]
    else:
        ids = [str(item) for item in raw_ids if item not in (None, '')]
    if not ids:
        return APIResponse(code=1, msg='请选择简历')

    status_id = request.data.get('resume_status', request.GET.get('resume_status', None))
    if status_id in (None, '', '0'):
        status = _pending_status()
    else:
        try:
            status = Label.objects.get(pk=status_id, type='status')
        except Label.DoesNotExist:
            return APIResponse(code=1, msg='状态不存在')

    updated = Submit.objects.filter(id__in=ids).update(resume_status=status)
    return APIResponse(code=0, msg=f'已更新 {updated} 份简历', data={'updated': updated})


@api_view(['GET'])
def match_result(request):
    """查询某条投递的人岗匹配分析结果（简历 vs 岗位）"""
    from ats.models import MatchResult
    from ats.serializers import MatchResultSerializer
    submit_id = request.GET.get('submitId', None)
    if not submit_id:
        return APIResponse(code=1, msg='submitId不能为空')
    result = MatchResult.objects.filter(submit_id=submit_id).first()
    if not result:
        # 分析尚未完成或异步失败
        return APIResponse(code=0, msg='暂无分析结果', data=None)
    return APIResponse(code=0, msg='查询成功', data=MatchResultSerializer(result).data)


@api_view(['POST'])
def rematch(request):
    """手动（重新）触发人岗匹配分析"""
    from ats.resume_jd_match_service import trigger_resume_jd_match_async
    submit_id = request.GET.get('submitId', None)
    if not submit_id:
        return APIResponse(code=1, msg='submitId不能为空')
    from ats.models import Submit
    if not Submit.objects.filter(pk=submit_id).exists():
        return APIResponse(code=1, msg='投递记录不存在')
    # 删除旧结果以强制重分析
    from ats.models import MatchResult
    MatchResult.objects.filter(submit_id=submit_id).delete()
    trigger_resume_jd_match_async(int(submit_id))
    return APIResponse(code=0, msg='已重新触发分析')
