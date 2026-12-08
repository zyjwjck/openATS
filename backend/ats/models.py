from django.db import models


class BaseEntity(models.Model):
    """集中声明各业务表共用的主键字段。"""
    id = models.BigAutoField(primary_key=True)

    class Meta:
        abstract = True


class BaseRecord(BaseEntity):
    """在通用主键之上补充统一的创建时间字段。"""
    create_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        abstract = True


class User(BaseRecord):
    GENDER_CHOICES = (
        ('M', '男'),
        ('F', '女'),
    )
    STATUS_CHOICES = (
        ('0', '正常'),
        ('1', '封号'),
    )
    RESUME_PUSH_CHOICES = (
        ('off', '关'),
        ('all', '全部'),
        ('high', '仅通知高度匹配的简历'),
    )
    username = models.CharField(max_length=50, null=True)
    password = models.CharField(max_length=50, null=True)
    role = models.CharField(max_length=2, blank=True, null=True)
    jd_role = models.CharField(max_length=2, blank=True, null=True)
    company = models.ForeignKey('Company', on_delete=models.SET_NULL, blank=True, null=True,
                                related_name='company_user')
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')
    nickname = models.CharField(blank=True, null=True, max_length=20)
    avatar = models.FileField(upload_to='avatar/', null=True)
    mobile = models.CharField(max_length=13, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    description = models.TextField(max_length=200, null=True)
    push_email = models.CharField(max_length=40, blank=True, null=True)
    push_switch = models.BooleanField(blank=True, null=True, default=False)
    resume_push_mode = models.CharField(max_length=10, choices=RESUME_PUSH_CHOICES,
                                        default='off', blank=True)
    admin_token = models.CharField(max_length=32, blank=True, null=True)
    token = models.CharField(max_length=32, blank=True, null=True)
    is_interviewer = models.BooleanField(default=False, verbose_name='可担任面试官')

    class Meta:
        db_table = "b_user"


class JobSeeker(BaseRecord):
    STATUS_CHOICES = (
        ('0', '正常'),
        ('1', '封号'),
    )
    EMPLOYMENT_CHOICES = (
        ('0', '未入职'),
        ('1', '已入职'),
        ('2', '已离职'),
    )
    username = models.CharField(max_length=50, null=True)
    password = models.CharField(max_length=50, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')
    employment_status = models.CharField(max_length=1, choices=EMPLOYMENT_CHOICES, default='0')
    nickname = models.CharField(blank=True, null=True, max_length=20)
    avatar = models.FileField(upload_to='avatar/', null=True)
    mobile = models.CharField(max_length=13, blank=True, null=True)
    email = models.CharField(max_length=50, blank=True, null=True)
    gender = models.CharField(max_length=1, choices=User.GENDER_CHOICES, blank=True, null=True)
    description = models.TextField(max_length=200, null=True)
    token = models.CharField(max_length=32, blank=True, null=True)

    class Meta:
        db_table = "b_job_seeker"


class Label(BaseRecord):
    TYPE_CHOICES = (
        ('label', '岗位标签'),
        ('status', '简历处理状态'),
        ('skill', '技能标签'),
        ('skill_category', '技能大类'),
        ('school', '院校标签'),
        ('school_group', '院校标签分组'),
    )
    title = models.CharField(max_length=100, blank=True, null=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='label')
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='children')
    flow_finished = models.CharField(max_length=1, choices=(('1', '是'), ('0', '否')),
                                     blank=True, null=True, default=None)

    class Meta:
        db_table = "b_label"


class RecruitType(BaseRecord):
    """招聘类型（校招/社招）——与普通标签 Tag 独立维护"""
    title = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "b_recruit_type"


class Classification(BaseRecord):
    list_display = ("title", "id")
    title = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.title

    class Meta:
        db_table = "b_classification"


class Resume(BaseEntity):
    JOB_STATUS_CHOICES = (
        ('', '不限'),
        ('在职看机会', '在职看机会'),
        ('在职可快速到岗', '在职可快速到岗'),
        ('已离职', '已离职'),
    )

    user = models.ForeignKey('JobSeeker', on_delete=models.CASCADE, blank=True, null=True,
                             related_name='user_resume')
    name = models.CharField(max_length=100, blank=True, null=True)
    cover = models.ImageField(upload_to='resume/', null=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    sex = models.CharField(max_length=100, blank=True, null=True)
    birthday = models.CharField(max_length=100, blank=True, null=True)
    education = models.CharField(max_length=100, blank=True, null=True)
    school = models.CharField(max_length=100, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    mobile = models.CharField(max_length=100, blank=True, null=True)
    intention_city = models.CharField(max_length=200, blank=True, null=True, default='')
    expect_salary = models.CharField(max_length=100, blank=True, null=True, default='')
    expect_jd = models.CharField(max_length=500, blank=True, null=True, default='')
    job_status = models.CharField(max_length=32, choices=JOB_STATUS_CHOICES, blank=True, default='')
    raw = models.FileField(upload_to='raw/', null=True)
    educations = models.JSONField(blank=True, null=True, default=list)
    works = models.JSONField(blank=True, null=True, default=list)
    projects = models.JSONField(blank=True, null=True, default=list)
    labels = models.ManyToManyField(Label, blank=True, related_name='resume_labels',
                                    db_table='b_resume_label')

    class Meta:
        db_table = "b_resume"


class Company(BaseEntity):
    title = models.CharField(max_length=100, blank=True, null=True)
    logo = models.ImageField(upload_to='company/', null=True)
    guimo = models.CharField(max_length=100, blank=True, null=True)
    hangye = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    website = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = "b_company"


class Jd(BaseRecord):
    STATUS_CHOICES = (
        ('0', '上架'),
        ('1', '下架'),
    )
    JD_TYPE_CHOICES = (
        ('全职', '全职'),
        ('兼职', '兼职'),
        ('实习', '实习'),
        ('实习生', '实习生'),
        ('临时', '临时'),
    )
    classification = models.ForeignKey(Classification, on_delete=models.CASCADE, blank=True, null=True,
                                       related_name='classification_jd')
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True,
                             related_name='user_jd')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, blank=True, null=True,
                                related_name='company_jd')
    labels = models.ManyToManyField(Label, blank=True, db_table='b_jd_label')
    recruit_types = models.ManyToManyField(RecruitType, blank=True)
    title = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='0')
    jd_type = models.CharField(max_length=20, choices=JD_TYPE_CHOICES, default='全职')
    age = models.CharField(max_length=20, default='不限')
    salary = models.CharField(max_length=50, blank=True, null=True)
    salary_min = models.IntegerField(blank=True, null=True)
    salary_max = models.IntegerField(blank=True, null=True)
    location = models.CharField(max_length=50, blank=True, null=True)
    work_expe = models.CharField(max_length=50, blank=True, null=True)
    education = models.CharField(max_length=50, blank=True, null=True)
    responsibilities = models.TextField(max_length=2000, blank=True, null=True)
    requirements = models.TextField(max_length=2000, blank=True, null=True)
    skills = models.JSONField(blank=True, null=True, default=list)
    pv = models.IntegerField(default=0)
    recommend_count = models.IntegerField(default=0)
    blocked = models.ManyToManyField('JobSeeker', blank=True, related_name="blocked_jds")
    block_count = models.IntegerField(default=0)
    collect = models.ManyToManyField('JobSeeker', blank=True, related_name="collect_jds")
    collect_count = models.IntegerField(default=0)

    class Meta:
        db_table = "b_jd"


class Submit(BaseRecord):
    """简历投递记录：求职者向岗位投递简历"""
    user = models.ForeignKey('JobSeeker', on_delete=models.CASCADE, null=True,
                             related_name='user_submit')
    jd = models.ForeignKey(Jd, on_delete=models.CASCADE, null=True,
                            related_name='jd_submit')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True,
                                related_name='company_submit')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, null=True,
                               related_name='resume_submit')
    resume_status = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True,
                                      blank=True, related_name='submit_resume_status')
    favorited = models.BooleanField(default=False, verbose_name='HR收藏')

    class Meta:
        db_table = "b_post"


class Communication(BaseRecord):
    user = models.ForeignKey('JobSeeker', on_delete=models.CASCADE, null=True, related_name='user_communication')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, related_name='company_communication')
    jd = models.ForeignKey(Jd, on_delete=models.CASCADE, null=True, related_name='jd_communication')
    sender_type = models.CharField(max_length=1, default='0')  # 0=求职者 1=HR
    content = models.CharField(max_length=2000, blank=True, null=True)
    is_resume = models.BooleanField(default=False)  # 是否发送简历

    class Meta:
        db_table = "b_communication"
        ordering = ['create_time']


class PrivacyConsent(BaseRecord):
    """隐私协议同意记录：一次同意一条，协议改版后可追溯历史。"""
    USER_TYPE_CHOICES = (
        ('jobseeker', '求职者'),
        ('user', '企业HR/管理员'),
    )
    SOURCE_CHOICES = (
        ('register', '注册'),
        ('login', '登录'),
        ('admin_create', '后台创建'),
    )
    user_id = models.BigIntegerField(db_index=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    version = models.CharField(max_length=30, blank=True, null=True)
    agreed = models.BooleanField(default=False)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='login')
    ip = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "b_privacy_consent"
        ordering = ['-create_time']
        indexes = [
            models.Index(fields=['user_type', 'user_id']),
        ]


class LoginLog(BaseEntity):
    username = models.CharField(max_length=50, blank=True, null=True)
    ip = models.CharField(max_length=100, blank=True, null=True)
    ua = models.CharField(max_length=200, blank=True, null=True)
    privacy_agreed = models.BooleanField(verbose_name='是否同意隐私协议', null=True, blank=True)
    log_time = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        db_table = "b_login_log"


class OpLog(BaseEntity):
    re_ip = models.CharField(max_length=100, blank=True, null=True)
    re_time = models.DateTimeField(auto_now_add=True, null=True)
    re_url = models.CharField(max_length=200, blank=True, null=True)
    re_method = models.CharField(max_length=10, blank=True, null=True)
    re_content = models.CharField(max_length=200, blank=True, null=True)
    access_time = models.CharField(max_length=10, blank=True, null=True)
    username = models.CharField(max_length=50, blank=True, null=True)
    role = models.CharField(max_length=20, blank=True, null=True)
    page = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = "b_op_log"


class ErrorLog(BaseEntity):
    ip = models.CharField(max_length=100, blank=True, null=True)
    url = models.CharField(max_length=200, blank=True, null=True)
    method = models.CharField(max_length=10, blank=True, null=True)
    content = models.CharField(max_length=200, blank=True, null=True)
    log_time = models.DateTimeField(auto_now_add=True, null=True)
    username = models.CharField(max_length=50, blank=True, null=True)
    role = models.CharField(max_length=20, blank=True, null=True)
    page = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = "b_error_log"


class Banner(BaseRecord):
    image = models.ImageField(upload_to='banner/', null=True)
    jd = models.ForeignKey(Jd, on_delete=models.CASCADE, null=True, related_name='jd_banner')

    class Meta:
        db_table = "b_banner"


class Haibao(BaseRecord):
    image = models.ImageField(upload_to='haibao/', null=True)
    link = models.CharField(max_length=500, blank=True, null=True)
    position = models.CharField(max_length=20, blank=True, null=True, default='全部')

    class Meta:
        db_table = "b_haibao"


class SystemNotice(BaseRecord):
    SOURCE_CHOICES = (
        ('all', '全部'),
        ('hr', '招聘方'),
        ('user', '求职者'),
    )
    title = models.CharField(max_length=100, blank=True, null=True)
    content = models.CharField(max_length=1000, blank=True, null=True)
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES, default='all', blank=True, null=True)
    recipient = models.ForeignKey('User', on_delete=models.SET_NULL, blank=True, null=True,
                                  related_name='personal_notices')
    biz_key = models.CharField(max_length=100, blank=True, null=True, db_index=True)
    # 定时发送
    send_time = models.DateTimeField(blank=True, null=True)
    is_pending = models.BooleanField(default=True)  # 待发送 / 已发送（有 send_time 默认 True，无 send_time 默认 False）

    class Meta:
        db_table = "b_system_notice"


class SiteConfig(BaseEntity):
    site_title = models.CharField(max_length=200, blank=True, null=True, default='')
    site_description = models.CharField(max_length=500, blank=True, null=True, default='')
    site_keywords = models.CharField(max_length=500, blank=True, null=True, default='')
    theme_color = models.CharField(max_length=20, blank=True, null=True, default='')
    official_url = models.CharField(max_length=500, blank=True, null=True, default='')
    icp = models.CharField(max_length=200, blank=True, null=True, default='')
    public_security = models.CharField(max_length=200, blank=True, null=True, default='')
    publish_number = models.CharField(max_length=200, blank=True, null=True, default='')
    credit_code = models.CharField(max_length=200, blank=True, null=True, default='')
    copyright = models.CharField(max_length=300, blank=True, null=True, default='')
    logo = models.CharField(max_length=500, blank=True, null=True, default='')
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_site_config"


class ChatTemplate(BaseRecord):
    """沟通话术模板：按登录用户 + 角色隔离，HR / 求职者各自维护"""
    user = models.IntegerField(null=True, blank=True)
    role = models.CharField(max_length=10, default='hr')  # hr / jobseeker
    title = models.CharField(max_length=100, blank=True, null=True)
    content = models.CharField(max_length=1000, blank=True, null=True)

    class Meta:
        db_table = "b_chat_template"
        ordering = ['-create_time']


class PromptConfig(BaseRecord):
    """AI 分析提示词配置：人岗匹配维度 + STAR 简历质量评估维度，后台可增删改查"""
    DIMENSION_CHOICES = (
        ('match', '匹配度'),
        ('strength', '优势'),
        ('weakness', '劣势'),
        ('risk', '风险点'),
        ('summary', '汇总分析'),
        ('star_situation', 'STAR-情境(S)'),
        ('star_task', 'STAR-任务(T)'),
        ('star_action', 'STAR-行动(A)'),
        ('star_result', 'STAR-结果(R)'),
        ('star_summary', 'STAR-综合评估'),
        ('ai_jd_match', 'AI岗位匹配'),
    )
    name = models.CharField(max_length=100, blank=True, null=True)
    dimension = models.CharField(max_length=20, choices=DIMENSION_CHOICES, default='match')
    # 归属模式：人岗匹配 / 简历质量评估 / AI岗位搜索 等，值可在后台自由新增
    scene = models.CharField(max_length=50, blank=True, null=True, default='人岗匹配')
    content = models.TextField(blank=True, null=True)
    enabled = models.BooleanField(default=True)
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_prompt_config"
        ordering = ['scene', 'dimension', 'id']


class ModelConfig(BaseRecord):
    """AI 模型配置：支持多种类型（LLM/OCR/文生图/embedding/rerank），后台可视化配置"""
    MODEL_TYPE_CHOICES = (
        ('llm', 'LLM 大语言模型'),
        ('ocr', 'OCR 文字识别'),
        ('text2image', '文生图'),
        ('embedding', 'Embedding 向量化'),
        ('rerank', 'Rerank 重排序'),
    )
    name = models.CharField(max_length=100, blank=True, null=True, default='')  # 配置名称，便于识别
    provider = models.CharField(max_length=50, blank=True, null=True, default='custom')  # 服务商标识
    model_type = models.CharField(max_length=20, choices=MODEL_TYPE_CHOICES, default='llm')
    api_key = models.CharField(max_length=500, blank=True, null=True, default='')
    base_url = models.CharField(max_length=500, blank=True, null=True, default='https://api.openai.com/v1')
    model = models.CharField(max_length=150, blank=True, null=True, default='gpt-4o-mini')
    supports_vision = models.BooleanField(default=False)  # 是否支持视觉（仅 LLM 有意义）
    timeout = models.IntegerField(default=120)
    temperature = models.FloatField(default=0.3)
    enabled = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)  # 同类型中的默认项
    remark = models.CharField(max_length=300, blank=True, null=True, default='')
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_model_config"
        ordering = ['model_type', '-is_default', 'id']


class MatchResult(BaseRecord):
    """人岗匹配分析结果：一条投递对应一条分析，已分析过不重复分析"""
    submit = models.OneToOneField(
        Submit, on_delete=models.CASCADE, null=True,
        related_name='match_result', db_column='post_id',
    )
    # 各维度评分 1-5 与分析摘要
    match_score = models.IntegerField(default=0)
    match_summary = models.TextField(blank=True, null=True)
    strength_score = models.IntegerField(default=0)
    strength_summary = models.TextField(blank=True, null=True)
    weakness_score = models.IntegerField(default=0)
    weakness_summary = models.TextField(blank=True, null=True)
    risk_score = models.IntegerField(default=0)
    risk_summary = models.TextField(blank=True, null=True)
    # 汇总
    overall_score = models.FloatField(default=0)   # 综合评分（各维度均值）
    overall_summary = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=10, default='done')  # done / failed
    error_msg = models.TextField(blank=True, null=True)
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_match_result"
        ordering = ['-create_time']


class ResumeQualityResult(BaseRecord):
    """简历质量评估结果：一条简历对应一条最新评估，按 STAR 原则打分并给出建议"""
    LEVEL_CHOICES = (
        ('高', '高'), ('中', '中'), ('低', '低'),
    )
    resume = models.OneToOneField(
        Resume, on_delete=models.CASCADE, null=True,
        related_name='quality_result',
    )
    # STAR 四维度评分（1-5）与点评
    situation_score = models.IntegerField(default=0)
    situation_comment = models.TextField(blank=True, null=True)
    task_score = models.IntegerField(default=0)
    task_comment = models.TextField(blank=True, null=True)
    action_score = models.IntegerField(default=0)
    action_comment = models.TextField(blank=True, null=True)
    result_score = models.IntegerField(default=0)
    result_comment = models.TextField(blank=True, null=True)
    # 汇总
    overall_score = models.FloatField(default=0)          # 综合评分（1-5）
    level = models.CharField(max_length=10, default='中')  # 高 / 中 / 低
    overall_summary = models.TextField(blank=True, null=True)
    suggestions = models.JSONField(default=list, blank=True, null=True)  # 优化建议列表
    status = models.CharField(max_length=10, default='done')  # done / failed
    error_msg = models.TextField(blank=True, null=True)
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_resume_quality_result"
        ordering = ['-create_time']


class AiJdLatest(BaseRecord):
    """AI 求职最近一次任务：每个求职者仅保留一条，不保存历史列表。"""
    user = models.OneToOneField('JobSeeker', on_delete=models.CASCADE,
                                related_name='ai_jd_latest')
    task_id = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=10, default='queued')
    progress = models.IntegerField(default=0)
    stage = models.CharField(max_length=30, blank=True, null=True)
    stage_tip = models.TextField(blank=True, null=True)
    degrade_reason = models.TextField(blank=True, null=True)
    error_msg = models.TextField(blank=True, null=True)
    results = models.JSONField(default=list, blank=True)
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_ai_jd_latest"


class ResumeEmbedding(BaseRecord):
    """简历语义向量：HR 全网检索时按需生成并缓存，避免重复调用 embedding 模型。"""
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name='embedding')
    vector = models.JSONField(default=list, blank=True)
    model_name = models.CharField(max_length=150, blank=True, null=True, default='')

    class Meta:
        db_table = "b_resume_embedding"
        ordering = ['-create_time']


class SearchDocument(models.Model):
    """统一搜索索引：简历与岗位共用，保存预计算的 BM25 字段词频与语义向量。

    content_hash 变化时重建索引；tokenizer_version / model_name 变化时强制重建，
    避免分词规则或向量模型升级后复用旧数据。
    """
    ENTITY_RESUME = 'resume'
    ENTITY_JD = 'jd'
    ENTITY_CHOICES = ((ENTITY_RESUME, '简历'), (ENTITY_JD, '岗位'))

    entity_type = models.CharField(max_length=10, choices=ENTITY_CHOICES, db_index=True)
    object_id = models.BigIntegerField(db_index=True)
    search_text = models.TextField(blank=True, null=True)
    bm25_fields = models.JSONField(default=dict, blank=True)
    field_lengths = models.JSONField(default=dict, blank=True)
    vector = models.JSONField(default=list, blank=True)
    model_name = models.CharField(max_length=150, blank=True, null=True, default='')
    content_hash = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    tokenizer_version = models.CharField(max_length=20, default='bm25-v1')
    is_active = models.BooleanField(default=True)
    indexed_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "b_search_document"
        unique_together = ('entity_type', 'object_id')
        ordering = ['-indexed_at']
        indexes = [
            models.Index(fields=['entity_type', 'is_active', 'object_id']),
        ]


class SearchTermStats(models.Model):
    """统一 BM25 词项统计：按实体类型 + 字段 + 词项维护文档频率。"""
    entity_type = models.CharField(max_length=10, db_index=True)
    field = models.CharField(max_length=30)
    term = models.CharField(max_length=100, db_index=True)
    df = models.IntegerField(default=0)

    class Meta:
        db_table = "b_search_term_stats"
        unique_together = ('entity_type', 'field', 'term')


class InterviewTransition(BaseRecord):
    """面试流转规则：按公司隔离，管理员在后台配置允许的 from->to 跳转。"""

    ENFORCE_CHOICES = (('hard', '硬校验'), ('soft', '软约束'))

    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True,
                                related_name='interview_transitions')
    from_status = models.CharField(max_length=30)
    to_status = models.CharField(max_length=30)
    action_label = models.CharField(max_length=50, blank=True, null=True)
    enforce = models.CharField(max_length=10, choices=ENFORCE_CHOICES, default='hard')
    actor_types = models.JSONField(default=list, blank=True)  # hr / interviewer / candidate
    require_confirm = models.BooleanField(default=False)  # 是否要求 HR 勾选已确认
    sort_order = models.IntegerField(default=0)

    class Meta:
        db_table = "b_interview_transition"
        ordering = ['company_id', 'sort_order', 'id']


class InterviewRound(BaseRecord):
    """面试轮次：一条投递可有多轮，每轮有独立状态、面试官与面试结果。"""

    STATUS_CHOICES = (
        ('INVITED', '已邀约'),
        ('ACCEPTED', '已接受'),
        ('INTERVIEWED', '已面试'),
        ('EVALUATED', '已评价'),
        ('PASSED', '已通过'),
        ('REJECTED', '已淘汰'),
    )
    RATING_CHOICES = (('high', '高'), ('mid', '中'), ('low', '低'))
    FORM_CHOICES = (('onsite', '现场'), ('video', '视频'), ('phone', '电话'))
    ACCEPT_SOURCE_CHOICES = (('candidate', '候选人在线接受'), ('hr_phone', 'HR 电话确认'))

    submit = models.ForeignKey(Submit, on_delete=models.CASCADE, null=True,
                               related_name='interview_rounds')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True,
                                related_name='interview_rounds')
    round_no = models.IntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='INVITED')
    interviewer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True,
                                    related_name='interviewing_rounds')
    accept_source = models.CharField(max_length=20, choices=ACCEPT_SOURCE_CHOICES,
                                     blank=True, null=True)
    scheduled_time = models.DateTimeField(blank=True, null=True)
    interview_form = models.CharField(max_length=10, choices=FORM_CHOICES,
                                      default='video', blank=True)
    location = models.CharField(max_length=500, blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    rating = models.CharField(max_length=10, choices=RATING_CHOICES, blank=True, null=True)
    passed = models.BooleanField(blank=True, null=True)
    update_time = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        db_table = "b_interview_round"
        ordering = ['submit_id', 'round_no']
        unique_together = ('submit', 'round_no')


class InterviewEvent(models.Model):
    """流转历史：每次状态变更写入一条不可变记录，构成面试时间线。"""

    round = models.ForeignKey(InterviewRound, on_delete=models.CASCADE,
                              related_name='events')
    from_status = models.CharField(max_length=20, blank=True, null=True)
    to_status = models.CharField(max_length=20)
    operator_type = models.CharField(max_length=20, blank=True, null=True)  # User / JobSeeker
    operator_id = models.BigIntegerField(blank=True, null=True)
    actor_type = models.CharField(max_length=20, blank=True, null=True)  # hr / interviewer / candidate
    note = models.TextField(blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "b_interview_event"
        ordering = ['create_time', 'id']
