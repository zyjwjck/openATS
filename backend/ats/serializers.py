import re

from rest_framework import serializers

from ats.models import (
    Jd, Classification, Label, RecruitType, User, JobSeeker, LoginLog, OpLog,
    Banner, Haibao, SystemNotice, ErrorLog, Company, Resume, Submit, SiteConfig,
    Communication, ChatTemplate, PromptConfig, MatchResult, ModelConfig,
    ResumeQualityResult, InterviewTransition, InterviewEvent, InterviewRound,
)

PENDING_STATUS_TITLE = '待筛选'
DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'


class _FullFieldsMeta:
    """全量字段序列化器的公共 Meta，子类只需声明 model。"""
    fields = '__all__'


def _datetime_field():
    """统一的时间字段格式，避免各序列化器重复书写。"""
    return serializers.DateTimeField(format=DATETIME_FORMAT, required=False)


def _resume_field(field_name):
    """生成读取投递关联简历字段的 SerializerMethodField 取值函数。"""
    def getter(self, obj):
        resume = getattr(obj, 'resume', None)
        return getattr(resume, field_name, '') if resume else ''
    return getter


def _resume_text(resume):
    """把简历中的可读文本拼成一个串，用于技能命中判断"""
    parts = []
    for key in ('expect_jd', 'school', 'education', 'intention_city'):
        value = getattr(resume, key, None)
        if value:
            parts.append(str(value))
    for field in ('works', 'projects'):
        items = getattr(resume, field, None) or []
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    for key in ('company', 'title', 'name', 'role', 'desc'):
                        value = item.get(key)
                        if value:
                            parts.append(str(value))
    return ' '.join(parts)


EDU_LEVELS = ['高中', '中专', '大专', '本科', '硕士', '博士']


def _edu_level(text):
    """返回学历等级序号，无法识别返回 None"""
    value = text or ''
    for index, level in enumerate(EDU_LEVELS):
        if level in value:
            return index
    return None


def calc_match_score(jd, resume):
    """按 期望岗位(40) + 技能(30) + 学历(15) + 城市(15) 四个维度计算匹配度，返回 (分数, 说明)"""
    if not jd or not resume:
        return 0, ''
    score = 10
    reasons = []

    expect_jd = (resume.expect_jd or '').strip()
    jd_title = (jd.title or '').strip()
    jd_skills = [str(s).strip() for s in (jd.skills or []) if str(s).strip()]

    if expect_jd and jd_title:
        if expect_jd in jd_title or jd_title in expect_jd:
            score += 40
            reasons.append('期望岗位匹配')
        else:
            words = [word for word in re.split(r'[\s/、,，]+', jd_title) if word]
            if any(word in expect_jd or expect_jd in word for word in words):
                score += 20
                reasons.append('期望岗位部分匹配')
    elif expect_jd or jd_title:
        score += 10

    if jd_skills:
        text = _resume_text(resume)
        hits = [skill for skill in jd_skills if skill in text]
        if hits:
            score += int(30 * len(hits) / len(jd_skills))
            reasons.append('技能命中%d项' % len(hits))

    jd_edu = (jd.education or '').strip()
    resume_edu = (resume.education or '').strip()
    if jd_edu and jd_edu != '不限':
        jd_lv, resume_lv = _edu_level(jd_edu), _edu_level(resume_edu)
        if resume_lv is not None and jd_lv is not None:
            if resume_lv >= jd_lv:
                score += 15
                reasons.append('学历匹配')
            else:
                score += 5
                reasons.append('学历低于要求')
        elif resume_edu and (resume_edu == jd_edu or resume_edu in jd_edu or jd_edu in resume_edu):
            score += 15
            reasons.append('学历匹配')
    else:
        score += 15

    jd_loc = (jd.location or '').strip()
    resume_city = (resume.intention_city or '').strip()
    if jd_loc and jd_loc != '不限':
        if resume_city and (jd_loc in resume_city or resume_city in jd_loc):
            score += 15
            reasons.append('城市匹配')
    else:
        score += 15

    return min(score, 100), '、'.join(reasons)


class RecruitTypeSerializer(serializers.ModelSerializer):
    class Meta(_FullFieldsMeta):
        model = RecruitType


class ClassificationSerializer(serializers.ModelSerializer):
    class Meta(_FullFieldsMeta):
        model = Classification


class LabelSerializer(serializers.ModelSerializer):
    parent_title = serializers.SerializerMethodField()

    class Meta(_FullFieldsMeta):
        model = Label

    def get_parent_title(self, obj):
        return obj.parent.title if obj.parent else '未分类'


class CompanySerializer(serializers.ModelSerializer):
    class Meta(_FullFieldsMeta):
        model = Company


class SiteConfigSerializer(serializers.ModelSerializer):
    class Meta(_FullFieldsMeta):
        model = SiteConfig


class UserSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    company_title = serializers.ReadOnlyField(source='company.title')

    class Meta(_FullFieldsMeta):
        model = User


class JobSeekerSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = JobSeeker


class LoginLogSerializer(serializers.ModelSerializer):
    log_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = LoginLog


class OpLogSerializer(serializers.ModelSerializer):
    re_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = OpLog


class ErrorLogSerializer(serializers.ModelSerializer):
    log_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = ErrorLog


class JdRecruitTypeMixin(serializers.Serializer):
    recruit_type_titles = serializers.SerializerMethodField()

    def get_recruit_type_titles(self, obj):
        return [tag.title for tag in obj.recruit_types.all()]


def _salary_text(minimum, maximum):
    if minimum and maximum:
        return f'{minimum}k-{maximum}k'
    if minimum:
        return f'{minimum}k以上'
    if maximum:
        return f'{maximum}k以下'
    return ''


class JdSerializer(JdRecruitTypeMixin, serializers.ModelSerializer):
    classification_title = serializers.ReadOnlyField(source='classification.title')
    company_title = serializers.ReadOnlyField(source='company.title')
    user_title = serializers.ReadOnlyField(source='user.username')
    application_count = serializers.SerializerMethodField()

    class Meta(_FullFieldsMeta):
        model = Jd

    def get_application_count(self, obj):
        return Submit.objects.filter(jd=obj).count()

    def create(self, validated_data):
        validated_data['salary'] = _salary_text(
            validated_data.get('salary_min'), validated_data.get('salary_max')
        )
        return super().create(validated_data)


class DetailJdSerializer(JdRecruitTypeMixin, serializers.ModelSerializer):
    classification_title = serializers.ReadOnlyField(source='classification.title')
    company_title = serializers.ReadOnlyField(source='company.title')

    class Meta:
        model = Jd
        exclude = ('blocked', 'collect',)


class UpdateJdSerializer(serializers.ModelSerializer):
    classification_title = serializers.ReadOnlyField(source='classification.title')

    class Meta:
        model = Jd
        exclude = ('blocked', 'collect',)

    def update(self, instance, validated_data):
        if 'salary_min' in validated_data or 'salary_max' in validated_data:
            minimum = validated_data.get('salary_min', instance.salary_min)
            maximum = validated_data.get('salary_max', instance.salary_max)
            validated_data['salary'] = _salary_text(minimum, maximum)
        return super().update(instance, validated_data)


class ListJdSerializer(JdRecruitTypeMixin, serializers.ModelSerializer):
    classification_title = serializers.ReadOnlyField(source='classification.title')
    company_title = serializers.ReadOnlyField(source='company.title')
    company_hangye = serializers.ReadOnlyField(source='company.hangye')
    company_guimo = serializers.ReadOnlyField(source='company.guimo')
    company_location = serializers.ReadOnlyField(source='company.location')

    class Meta:
        model = Jd
        exclude = ('blocked', 'collect', 'responsibilities', 'requirements',)


class ResumeSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')
    avatar = serializers.SerializerMethodField()
    label_titles = serializers.SerializerMethodField()

    def get_avatar(self, obj):
        user = getattr(obj, 'user', None)
        return str(user.avatar) if user and user.avatar else ''

    def get_label_titles(self, obj):
        if not obj.pk:
            return []
        return [label.title for label in obj.labels.all()]

    class Meta(_FullFieldsMeta):
        model = Resume


class SubmitSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    jd_title = serializers.ReadOnlyField(source='jd.title')
    jd_id = serializers.ReadOnlyField(source='jd.id')
    company_title = serializers.ReadOnlyField(source='company.title')
    user_username = serializers.ReadOnlyField(source='user.username')
    resume_name = serializers.SerializerMethodField()
    user_nickname = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()
    resume_status_title = serializers.SerializerMethodField()
    resume_labels = serializers.SerializerMethodField()
    resume_expect_jd = serializers.SerializerMethodField()
    resume_education = serializers.SerializerMethodField()
    resume_school = serializers.SerializerMethodField()
    resume_intention_city = serializers.SerializerMethodField()
    resume_expect_salary = serializers.SerializerMethodField()
    latest_company = serializers.SerializerMethodField()
    latest_position = serializers.SerializerMethodField()
    match_score = serializers.SerializerMethodField()
    match_desc = serializers.SerializerMethodField()
    match_source = serializers.SerializerMethodField()

    get_resume_expect_jd = _resume_field('expect_jd')
    get_resume_education = _resume_field('education')
    get_resume_school = _resume_field('school')
    get_resume_intention_city = _resume_field('intention_city')
    get_resume_expect_salary = _resume_field('expect_salary')

    def get_resume_name(self, obj):
        return obj.resume.name if getattr(obj, 'resume', None) else None

    def get_user_nickname(self, obj):
        user = getattr(obj, 'user', None)
        if not user:
            return ''
        return user.nickname or user.username or ''

    def get_user_avatar(self, obj):
        user = getattr(obj, 'user', None)
        if not user or not user.avatar:
            return ''
        return str(user.avatar)

    def get_resume_status_title(self, obj):
        status = getattr(obj, 'resume_status', None)
        if status:
            return status.title
        pending = Label.objects.filter(type='status', title=PENDING_STATUS_TITLE).first()
        return pending.title if pending else PENDING_STATUS_TITLE

    def get_resume_labels(self, obj):
        resume = getattr(obj, 'resume', None)
        if not resume or not resume.pk:
            return []
        return [label.title for label in resume.labels.all()]

    def _latest_work(self, obj):
        resume = getattr(obj, 'resume', None)
        works = (resume.works if resume else None) or []
        if not isinstance(works, list):
            return None
        for work in works:
            if isinstance(work, dict) and (work.get('company') or work.get('title')):
                return work
        return None

    def get_latest_company(self, obj):
        work = self._latest_work(obj)
        return (work.get('company') or '') if work else ''

    def get_latest_position(self, obj):
        work = self._latest_work(obj)
        return (work.get('title') or work.get('name') or '') if work else ''

    def _ai_match(self, obj):
        """读取该投递的 AI 人岗匹配结果，找不到返回 None"""
        return getattr(obj, 'match_result', None)

    def get_match_source(self, obj):
        ai = self._ai_match(obj)
        if ai and ai.status == 'done':
            return 'ai'
        return 'rule'

    def get_match_score(self, obj):
        ai = self._ai_match(obj)
        if ai and ai.status == 'done' and ai.overall_score:
            # AI 综合评分 1-5 换算成百分比展示
            return min(100, max(0, round(float(ai.overall_score) / 5 * 100)))
        score, _ = calc_match_score(getattr(obj, 'jd', None), getattr(obj, 'resume', None))
        return score

    def get_match_desc(self, obj):
        ai = self._ai_match(obj)
        if ai and ai.status == 'done' and ai.overall_summary:
            parts = [f'综合：{ai.overall_summary}']
            for label, field in (
                ('匹配度', 'match'), ('优势', 'strength'),
                ('劣势', 'weakness'), ('风险点', 'risk'),
            ):
                summary = getattr(ai, f'{field}_summary', None)
                score = getattr(ai, f'{field}_score', 0)
                if summary:
                    parts.append(f'{label}（{score}分）：{summary}')
            return '\n'.join(parts)
        _, desc = calc_match_score(getattr(obj, 'jd', None), getattr(obj, 'resume', None))
        return desc

    class Meta(_FullFieldsMeta):
        model = Submit


class CommunicationSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    jd_title = serializers.SerializerMethodField()
    company_title = serializers.SerializerMethodField()
    classification_title = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    work_expe = serializers.SerializerMethodField()
    education = serializers.SerializerMethodField()
    jd_type = serializers.SerializerMethodField()
    recruit_type_titles = serializers.SerializerMethodField()

    class Meta:
        model = Communication
        fields = ['id', 'user', 'company', 'jd', 'sender_type', 'content', 'is_resume', 'create_time',
                  'user_name', 'jd_title', 'company_title', 'classification_title',
                  'location', 'work_expe', 'education', 'jd_type',
                  'recruit_type_titles']

    def get_user_name(self, obj):
        return obj.user.username if obj.user else ''

    def get_jd_title(self, obj):
        return obj.jd.title if obj.jd else ''

    def get_company_title(self, obj):
        return obj.company.title if obj.company else ''

    def get_classification_title(self, obj):
        return obj.jd.classification.title if obj.jd and obj.jd.classification else ''

    def get_location(self, obj):
        return obj.jd.location if obj.jd else ''

    def get_work_expe(self, obj):
        return obj.jd.work_expe if obj.jd else ''

    def get_education(self, obj):
        return obj.jd.education if obj.jd else ''

    def get_jd_type(self, obj):
        return obj.jd.jd_type if obj.jd else ''

    def get_recruit_type_titles(self, obj):
        if not obj.jd:
            return []
        return [tag.title for tag in obj.jd.recruit_types.all()]

    def update(self, instance, validated_data):
        self._compute_salary(validated_data)
        return super().update(instance, validated_data)


class ChatTemplateSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = ChatTemplate


class BannerSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    title = serializers.ReadOnlyField(source='jd.title')

    class Meta(_FullFieldsMeta):
        model = Banner


class HaibaoSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = Haibao


class SystemNoticeSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    send_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = SystemNotice


class InterviewTransitionSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = InterviewTransition


class InterviewEventSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = InterviewEvent


class InterviewRoundSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    scheduled_time = _datetime_field()
    interviewer_name = serializers.SerializerMethodField()
    candidate_name = serializers.SerializerMethodField()
    candidate_username = serializers.SerializerMethodField()
    jd_title = serializers.SerializerMethodField()

    class Meta(_FullFieldsMeta):
        model = InterviewRound

    def get_interviewer_name(self, obj):
        interviewer = getattr(obj, 'interviewer', None)
        if not interviewer:
            return ''
        return getattr(interviewer, 'nickname', None) or getattr(interviewer, 'username', None) or ''

    def get_candidate_name(self, obj):
        # 优先取简历姓名，其次账号昵称/用户名
        resume = getattr(obj.submit, 'resume', None) if obj.submit else None
        resume_name = getattr(resume, 'name', None) if resume else None
        if resume_name:
            return resume_name
        seeker = getattr(obj.submit, 'user', None) if obj.submit else None
        return (getattr(seeker, 'nickname', None) or getattr(seeker, 'username', None)) if seeker else ''

    def get_candidate_username(self, obj):
        seeker = getattr(obj.submit, 'user', None) if obj.submit else None
        return getattr(seeker, 'username', None) if seeker else ''

    def get_jd_title(self, obj):
        jd = getattr(obj.submit, 'jd', None) if obj.submit else None
        return getattr(jd, 'title', None) if jd else ''


class InterviewRoundCandidateSerializer(serializers.ModelSerializer):
    """候选人专用：仅暴露状态、轮次、时间与是否通过，不含意见/评级/面试官等内部字段。"""
    create_time = _datetime_field()
    scheduled_time = _datetime_field()
    jd_title = serializers.SerializerMethodField()

    class Meta:
        model = InterviewRound
        fields = ['id', 'round_no', 'status', 'scheduled_time', 'interview_form', 'passed', 'create_time', 'jd_title']

    def get_jd_title(self, obj):
        jd = getattr(obj.submit, 'jd', None) if obj.submit else None
        return getattr(jd, 'title', None) if jd else ''


class PromptConfigSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    update_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = PromptConfig


class ModelConfigSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    update_time = _datetime_field()

    class Meta(_FullFieldsMeta):
        model = ModelConfig


class MatchResultSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    update_time = _datetime_field()
    submit_id = serializers.ReadOnlyField(source='submit.id')
    jd_title = serializers.ReadOnlyField(source='submit.jd.title')

    class Meta(_FullFieldsMeta):
        model = MatchResult


class ResumeQualityResultSerializer(serializers.ModelSerializer):
    create_time = _datetime_field()
    update_time = _datetime_field()
    resume_id = serializers.ReadOnlyField(source='resume.id')

    class Meta(_FullFieldsMeta):
        model = ResumeQualityResult
