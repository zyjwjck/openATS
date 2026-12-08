"""
AI 求职引擎：召回 -> 过滤 -> LLM/Rerank/向量/BM25/规则 多信号匹配排序 -> 返回结果。

本模块服务于「AI 求职」(求职者主动触发的岗位智能推荐)。
岗位的文本索引与向量索引复用 search_index_service 统一检索组件
（SearchDocument / search_documents），与 HR 简历搜索共用同一套索引字段、
分词版本 bm25-v2、Embedding 模型与分数校准逻辑，避免重复计算：仅对简历
查询文本做一次 embedding，岗位向量与词频直接读预计算索引。
用户输入关键词的简单岗位搜索见 ats/views/index/jd.py。

模型配置由 ai_model_config.load_config 读取，按 OpenAI 兼容协议调用。
AI 岗位搜索提示词由后台「提示词配置 → AI岗位搜索 → ai_jd_match」提供，
未配置时使用内置 DEFAULT_AI_SEARCH_JD_PROMPT。模型不可用时按规则降级。
"""
import json
import logging
import math
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(PROJECT_ROOT / 'agent'), str(PROJECT_ROOT / 'backend')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from ai_model_config import load_config

logger = logging.getLogger("agent.ai_search_jd_engine")

# 最终展示阈值
MIN_MATCH_SCORE = 50

AI_SEARCH_JD_STAGES = [
    ('validate', 5, '正在核对你的简历与求职意向…'),
    ('recall', 25, '正在理解你的简历并语义召回合适的岗位…'),
    ('filter', 45, '正在排除已屏蔽、已结束流程的岗位…'),
    ('rank', 75, '正在结合语义、关键词与规则计算岗位匹配度…'),
    ('finish', 95, '正在整理推荐结果…'),
]
AI_SEARCH_JD_FINISH_TIP = '推荐已生成，祝你求职顺利！'

# 最终匹配度权重（可用信号会自动归一化，缺项不影响其余项）
LLM_WEIGHT = 0.35        # 提示词驱动的大模型职业方向/技能判断
RERANK_WEIGHT = 0.20     # Rerank 模型相关性
VECTOR_WEIGHT = 0.08     # 校准后的语义相似度（降低底噪影响）
RULE_WEIGHT = 0.22       # 期望岗位/技能/城市/薪资/学历的硬规则
BM25_WEIGHT = 0.15       # 字段加权 BM25 词频相关性
VECTOR_RECALL_TOP = 30

# BM25 字段权重：标题/分类/技能主导，职责要求次之，地点薪资仅作弱信号
BM25_FIELD_WEIGHTS = {
    'title': 3.0,
    'classification': 2.0,
    'skills': 2.0,
    'responsibilities': 1.0,
    'requirements': 1.0,
    'education': 0.5,
    'work_expe': 0.5,
    'location': 0.3,
    'salary': 0.3,
}
BM25_K1 = 1.5
BM25_B = 0.75

# 长文本 embedding 的通用相似度底噪：0.6 左右并不代表真正相关，需先扣底再权重化
VECTOR_BASELINE = 0.50
VECTOR_SPAN = 0.40
LLM_BATCH_SIZE = 2
LLM_SCORE_TOP = 6   # 提示词含职责/经历细节，模型较慢；只精筛初排前 6 个岗位
AI_SEARCH_JD_PROMPT_SCENE = 'AI岗位搜索'
AI_SEARCH_JD_PROMPT_DIMENSION = 'ai_jd_match'

DEFAULT_AI_SEARCH_JD_PROMPT = """你是资深招聘匹配专家。请逐条评估求职者与岗位的匹配度，只输出 JSON 数组，不要输出多余文字。

请基于证据按以下维度综合判断，不要只看文字表面相似度：
1. 岗位类型与领域：岗位职责所属的职业方向和行业领域，是否与简历期望岗位、过往工作职位、项目所属领域一致。跨领域（例如后端开发转用户运营/采购/法务）应判低分。
2. 工作经历：岗位要求的年限、职级、核心职责，是否能从简历工作经历中的公司、职位、职责范围和成果找到对应证据；层级或年限不足要扣分。
3. 项目经历：岗位技术要求是否能在简历项目中找到具体佐证（技术栈、业务场景、系统规模、量化产出）。有真实项目支撑可加分，空泛描述不能加分。
4. 学历与专业：岗位学历/专业要求与简历学历、专业、院校是否匹配。
5. 特殊经验要求：如果岗位明确要求特定行业经验（金融/电商/教育/医疗/物流等）、特定企业背景（如大型互联网公司/上市公司/外企/初创）、特定岗位历史经验（如带团队、ToB、出海、推荐系统、支付、供应链），必须逐条在简历中核对；简历没有相关经历要显著扣分，不能因为措辞相近就给高分。
6. 泛管理岗（总监/经理/主管等）只有在简历中有明确管理职责、团队规模或相应项目主导证据时才可给高分；没有证据就按实际经历打分，不要因岗位名称高级而抬高。
7. 薪资与地点：明显超出预期或无交集适度扣分。

输出 JSON：[{"index": 岗位序号, "score": 0-100整数, "reason": "不超过40字，写明匹配或不匹配的关键证据"}, ...]

简历（含期望岗位、工作与项目经历、教育背景）：
{resume_text}

岗位列表（每条以 [序号] 开头，含职责与任职要求原文）：
{jds_text}
"""


# ------------------------------ 模型调用 ------------------------------

def _post_json(url, payload, api_key, timeout):
    headers = {'Authorization': 'Bearer ' + api_key, 'Content-Type': 'application/json'}
    req = urllib.request.Request(
        url.rstrip('/'), data=json.dumps(payload).encode('utf-8'), headers=headers
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _llm_chat(prompt, cfg):
    """调用 LLM chat/completions，返回文本回复。"""
    payload = {
        'model': cfg['model'],
        'messages': [{'role': 'user', 'content': prompt}],
        'temperature': 0.1,
    }
    result = _post_json(
        cfg['base_url'].rstrip('/') + '/chat/completions',
        payload, cfg['api_key'], cfg.get('timeout') or 120,
    )
    return result['choices'][0]['message']['content']


def _parse_llm_json(text):
    """兼容 ```json 包裹和前后多余文字，抽出第一个 JSON 数组。"""
    if not text:
        return None
    cleaned = re.sub(r'```(?:json)?', '', str(text), flags=re.IGNORECASE).strip()
    start, end = cleaned.find('['), cleaned.rfind(']')
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(cleaned[start:end + 1])
        return value if isinstance(value, list) else None
    except (ValueError, TypeError):
        return None


def load_ai_search_jd_prompt():
    """后台「提示词配置 → AI岗位搜索 → ai_jd_match」，未配置走内置提示词。"""
    try:
        from ats.models import PromptConfig
        row = PromptConfig.objects.filter(
            scene=AI_SEARCH_JD_PROMPT_SCENE, dimension=AI_SEARCH_JD_PROMPT_DIMENSION, enabled=True
        ).order_by('-id').first()
        if row and (row.content or '').strip():
            return row.content
    except Exception as exc:
        logger.warning('读取 AI 求职提示词失败，使用内置提示词: %s', exc)
    return DEFAULT_AI_SEARCH_JD_PROMPT


def _valid_config(cfg):
    key = (cfg.get('api_key') or '').strip()
    base = (cfg.get('base_url') or '').strip()
    if not key or key.startswith('http://') or key.startswith('https://'):
        return False
    return base.startswith('http')


def embed_texts(texts):
    """调用 Embedding 模型返回向量列表；不可用返回 None。"""
    cfg = load_config('embedding')
    if not _valid_config(cfg):
        logger.warning('Embedding 配置不可用（api_key/base_url 无效）')
        return None
    try:
        result = _post_json(
            cfg['base_url'] + '/embeddings',
            {'model': cfg['model'], 'input': texts},
            cfg['api_key'], cfg.get('timeout') or 30,
        )
        return [item['embedding'] for item in result['data']]
    except Exception as exc:
        logger.warning('Embedding 调用失败: %s', exc)
        return None


def rerank_documents(query, documents):
    """调用 Rerank 模型返回 0-1 相关性分数；不可用返回 None。"""
    cfg = load_config('rerank')
    if not _valid_config(cfg):
        logger.warning('Rerank 配置不可用（api_key/base_url 无效）')
        return None
    try:
        result = _post_json(
            cfg['base_url'] + '/rerank',
            {'model': cfg['model'], 'query': query, 'documents': documents,
             'return_documents': False},
            cfg['api_key'], cfg.get('timeout') or 30,
        )
        scores = [0.0] * len(documents)
        for item in result.get('results', []):
            idx = item.get('index')
            if idx is not None and 0 <= idx < len(scores):
                scores[idx] = float(item.get('relevance_score') or 0)
        return scores
    except Exception as exc:
        logger.warning('Rerank 调用失败: %s', exc)
        return None


def cosine_similarity(a, b):
    if not a or not b:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


# ------------------------------ 文本构造 ------------------------------

def build_ai_resume_text(resume):
    """构造简历语义向量文本，覆盖简历全部可检索字段。"""
    labels = []
    try:
        labels = [t.title for t in resume.labels.all() if t.title]
    except Exception:
        pass
    username = ''
    try:
        username = resume.user.username if resume.user else ''
    except Exception:
        pass
    parts = [
        f'姓名:{resume.name or ""}',
        f'用户名:{username}' if username else '',
        f'性别:{resume.sex or ""}',
        f'出生年月:{resume.birthday or ""}',
        f'期望岗位:{resume.expect_jd or ""}',
        f'期望城市:{resume.intention_city or ""}',
        f'期望薪资:{resume.expect_salary or ""}',
        f'学历:{resume.education or ""}',
        f'院校:{resume.school or ""}',
        f'技能标签:{", ".join(labels)}' if labels else '',
        f'邮箱:{resume.email or ""}',
        f'手机:{resume.mobile or ""}',
    ]
    for field, label in (('educations', '教育经历'), ('works', '工作经历'), ('projects', '项目经历')):
        value = getattr(resume, field, None)
        if value:
            parts.append(f'{label}:{json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value}')
    return ' '.join(str(p) for p in parts if p)


def build_ai_search_jd_text(jd):
    classification = jd.classification.title if jd.classification_id and jd.classification else ''
    parts = [jd.title or '', classification, jd.jd_type or '', jd.location or '',
             jd.education or '', jd.work_expe or '', jd.salary or '']
    skills = jd.skills or []
    if isinstance(skills, list):
        parts.extend(str(s) for s in skills)
    return ' '.join(parts)


def _json_lines(value, limit=800):
    if not value:
        return ''
    if isinstance(value, str):
        text = value
    elif isinstance(value, list):
        lines = []
        for item in value:
            if isinstance(item, dict):
                lines.append('、'.join(f'{k}:{v}' for k, v in item.items() if v not in (None, '')))
            else:
                lines.append(str(item))
        text = '\n'.join(lines)
    else:
        text = str(value)
    return text[:limit]


def _bm25_tokens(text):
    """中英文混合分词：英文/数字整词 + 中文二元字组，无需额外分词依赖。"""
    if not text:
        return []
    value = str(text).lower()
    tokens = re.findall(r'[a-z0-9]+(?:[.+#-][a-z0-9]+)*', value)
    for seq in re.findall(r'[\u4e00-\u9fff]+', value):
        if len(seq) == 1:
            tokens.append(seq)
        else:
            tokens.extend(seq[i:i + 2] for i in range(len(seq) - 1))
    return tokens


def build_bm25_jd_fields(jd):
    skills = jd.skills if isinstance(jd.skills, list) else []
    classification = ''
    if jd.classification_id and jd.classification:
        classification = jd.classification.title or ''
    return {
        'title': jd.title or '',
        'classification': classification,
        'skills': ' '.join(str(s) for s in skills),
        'responsibilities': jd.responsibilities or '',
        'requirements': jd.requirements or '',
        'education': jd.education or '',
        'work_expe': jd.work_expe or '',
        'location': jd.location or '',
        'salary': jd.salary or '',
    }


def build_bm25_resume_fields(resume):
    """构造简历 BM25 分字段文本，覆盖全部可检索字段，不截断内容。"""
    labels = []
    try:
        labels = [t.title for t in resume.labels.all() if t.title]
    except Exception:
        pass
    username = ''
    try:
        username = resume.user.username if resume.user else ''
    except Exception:
        pass
    work_titles = []
    work_companies = []
    try:
        for work in (resume.works or []):
            if isinstance(work, dict):
                if work.get('title'):
                    work_titles.append(str(work['title']))
                if work.get('company'):
                    work_companies.append(str(work['company']))
    except (AttributeError, TypeError):
        pass
    works_text = _json_lines(resume.works, limit=100000)
    projects_text = _json_lines(resume.projects, limit=100000)
    educations_text = _json_lines(resume.educations, limit=100000)
    return {
        'name': ' '.join(filter(None, [resume.name or '', username])),
        'title': ' '.join(filter(None, [resume.expect_jd or ''] + work_titles)),
        'classification': resume.expect_jd or '',
        'skills': ' '.join(labels),
        'responsibilities': (projects_text + ' ' + works_text).strip(),
        'requirements': works_text,
        'education': ' '.join(filter(None, [resume.education or '', resume.school or '', educations_text])),
        'school': resume.school or '',
        'work_expe': ' '.join(work_companies),
        'location': resume.intention_city or '',
        'salary': resume.expect_salary or '',
        'contact': ' '.join(filter(None, [resume.email or '', resume.mobile or '', resume.birthday or ''])),
    }


def compute_bm25_scores(resume, jds):
    """[备用/兼容] 实时计算字段加权 BM25，返回 {jd_id: 0-1}。

    AI 求职主流程已改用 search_jds_by_index（统一索引 search_documents），
    不再逐岗位实时计算；此函数保留供离线脚本或降级场景使用。
    """
    if not jds:
        return {}
    fields_list = [build_bm25_jd_fields(jd) for jd in jds]
    n = len(jds)
    docs = {f: [_bm25_tokens(item.get(f, '')) for item in fields_list] for f in BM25_FIELD_WEIGHTS}
    avgdl = {f: (sum(len(d) for d in docs[f]) / n) or 1.0 for f in docs}
    df = {f: Counter(term for tokens in d for term in set(tokens)) for f, d in docs.items()}
    idf = {
        f: {term: max(0.01, math.log(1 + (n - freq + 0.5) / (freq + 0.5)))
            for term, freq in counter.items()}
        for f, counter in df.items()
    }

    query_fields = build_bm25_resume_fields(resume)
    query = Counter()
    for field, weight in BM25_FIELD_WEIGHTS.items():
        for term, count in Counter(_bm25_tokens(query_fields.get(field, ''))).items():
            query[term] += weight * count

    raw_scores = []
    for i in range(n):
        total = 0.0
        for field in BM25_FIELD_WEIGHTS:
            tf = Counter(docs[field][i])
            dl = max(1, len(docs[field][i]))
            normalizer = BM25_K1 * (1 - BM25_B + BM25_B * dl / avgdl[field])
            for term, query_weight in query.items():
                freq = tf.get(term, 0)
                if not freq:
                    continue
                total += (query_weight * idf[field].get(term, 0.01)
                          * (freq * (BM25_K1 + 1)) / (freq + normalizer))
        raw_scores.append(total)

    upper = max(raw_scores) or 1.0
    return {jd.id: max(0.0, min(1.0, score / upper)) for jd, score in zip(jds, raw_scores)}


def build_ai_llm_resume_text(resume):
    """给 LLM 看的结构化简历，突出期望岗位和工作职位，避免长文本淹没方向信息。"""
    labels = []
    try:
        labels = [t.title for t in resume.labels.all() if t.title]
    except Exception:
        pass
    works = _json_lines(resume.works) or '无'
    return '\n'.join([
        f'期望岗位：{resume.expect_jd or "未填写"}',
        f'期望城市：{resume.intention_city or "未填写"}',
        f'期望薪酬：{resume.expect_salary or "未填写"}k',
        f'学历：{resume.education or "未填写"}，毕业院校：{resume.school or "未填写"}',
        f'技能标签：{"、".join(labels) if labels else "无"}',
        '教育经历：' + (_json_lines(resume.educations) or '无'),
        '工作经历：' + works,
        '项目经历：' + (_json_lines(resume.projects) or '无'),
    ])


def build_ai_llm_jd_text(jd, index=None):
    prefix = f'[{index}] ' if index else ''
    skills = jd.skills or []
    if not isinstance(skills, list):
        skills = []
    return '\n'.join([
        prefix + f'岗位：{jd.title or ""}（{jd.jd_type or ""}）｜地点：{jd.location or ""}'
                 f'｜薪资：{jd.salary or ""}｜学历：{jd.education or "不限"}'
                 f'｜经验：{jd.work_expe or "不限"}',
        f'技能要求：{"、".join(str(s) for s in skills) if skills else "无"}',
        f'岗位职责：{(jd.responsibilities or "")[:400] or "无"}',
        f'任职要求（含行业/企业/历史经验要求）：{(jd.requirements or "")[:400] or "无"}',
    ])


def calibrated_vector_score(sim):
    """扣掉长文本 embedding 的通用相似度底噪，再线性拉伸到 0-1。"""
    if sim is None:
        return None
    return max(0.0, min(1.0, (float(sim) - VECTOR_BASELINE) / VECTOR_SPAN))


def llm_score_jds(resume, jds):
    """按后台提示词批量给岗位打 0-100 分，返回 {jd_id: {score, reason}}；不可用返回 None。"""
    cfg = load_config('llm')
    if not _valid_config(cfg):
        logger.warning('LLM 配置不可用，AI 求职将使用规则与语义评分')
        return None
    prompt_template = load_ai_search_jd_prompt()
    resume_text = build_ai_llm_resume_text(resume)
    result = {}
    for start in range(0, len(jds), LLM_BATCH_SIZE):
        batch = jds[start:start + LLM_BATCH_SIZE]
        jds_text = '\n\n'.join(
            build_ai_llm_jd_text(jd, start + i + 1) for i, jd in enumerate(batch)
        )
        prompt = prompt_template.replace('{resume_text}', resume_text).replace('{jds_text}', jds_text)
        try:
            parsed = _parse_llm_json(_llm_chat(prompt, cfg)) or []
        except Exception as exc:
            logger.warning('LLM 岗位匹配第 %d-%d 批调用失败: %s', start + 1, start + len(batch), exc)
            continue
        for item in parsed:
            try:
                idx = int(item.get('index')) - 1
                score = int(float(item.get('score')))
            except (TypeError, ValueError):
                continue
            if 0 <= idx < len(batch) and 0 <= score <= 100:
                jd = batch[idx]
                result[jd.id] = {
                    'score': score,
                    'reason': str(item.get('reason') or '').strip()[:60],
                }
    return result or None


# ------------------------------ 统一索引检索 ------------------------------

def search_jds_by_index(resume, jd_ids=None):
    """用统一索引检索岗位，与 HR 简历搜索共用 search_documents 组件。

    查询文本为简历文本，岗位侧的词频与向量均来自预计算索引，
    因此只需对查询做一次 embedding，不再对每个岗位重复生成向量。
    返回 (score_map, semantic_available)，score_map 结构与简历搜索一致：
    {jd_id: {'score', 'text_score', 'vector_score', 'reasons'}}；
    其中 vector_score 已是校准后的 0-1 值，与简历搜索完全对齐。
    """
    from search_index_service import search_documents

    query_text = build_ai_resume_text(resume)
    return search_documents('jd', query_text, allowed_ids=jd_ids, mode='hybrid')


# ------------------------------ 召回与过滤 ------------------------------

def recall_ai_search_jds(resume, index_scores=None):
    """意向召回 + 统一索引召回，合并去重。返回 (jd_ids, used_vector, vector_scores)。

    index_scores 为 search_jds_by_index 的结果（校准后分数），
    vector_scores 直接透传其中已校准的向量分，供排序阶段复用。
    """
    from ats.models import Jd

    jds = list(Jd.objects.filter(status='0'))
    keyword_ids = []
    city = (resume.intention_city or '').strip()
    labels = []
    try:
        labels = [t.title for t in resume.labels.all() if t.title]
    except Exception:
        pass

    for jd in jds:
        if city and city in (jd.location or ''):
            keyword_ids.append(jd.id)
            continue
        skills = jd.skills or []
        if isinstance(skills, list) and any(t in ' '.join(str(s) for s in skills) for t in labels):
            keyword_ids.append(jd.id)

    result_ids = list(dict.fromkeys(keyword_ids))
    index_scores = index_scores or {}
    vector_scores = {
        jid: item['vector_score']
        for jid, item in index_scores.items()
        if item.get('vector_score') is not None
    }
    if index_scores:
        ranked = sorted(index_scores, key=lambda i: index_scores[i]['score'], reverse=True)
        index_ids = ranked[:VECTOR_RECALL_TOP]
        result_ids = list(dict.fromkeys(result_ids + index_ids))
    return result_ids, bool(vector_scores), vector_scores


def filter_ai_search_jds(jd_ids, user):
    """排除非上架、已屏蔽、当前用户已结束面试流程的岗位。"""
    from ats.models import Jd, Submit

    if not jd_ids:
        return []
    qs = Jd.objects.filter(id__in=jd_ids, status='0').exclude(blocked=user)
    finished_ids = Submit.objects.filter(
        user=user, resume_status__flow_finished='1'
    ).values_list('jd_id', flat=True)
    return list(qs.exclude(id__in=finished_ids))


# ------------------------------ 排序与理由 ------------------------------

TITLE_FAMILIES = {
    '后端': ('java', '后端', '服务端', 'spring', 'golang', 'python', 'php', 'c++', '.net', '架构'),
    '前端': ('前端', 'web', 'vue', 'react', 'javascript', 'h5', '小程序'),
    '测试': ('测试', 'qa', '质量'),
    '运维': ('运维', 'devops', 'sre', '实施'),
    '算法': ('算法', '人工智能', '机器学习', 'ai', '推荐'),
    '数据': ('数据', '数仓', 'bi', '分析'),
    '产品': ('产品',),
    '设计': ('设计', 'ui', 'ux', '交互', '视觉'),
    '运营': ('运营',),
    '客服': ('客服', '售后', '投诉'),
    '采购': ('采购', '供应商'),
    '人力': ('人力', 'hr', '招聘', '人事'),
    '法务': ('法务', '律师', '合规'),
    '硬件': ('硬件', '电子', '嵌入式'),
    '移动': ('android', 'ios', '移动端'),
}
def _title_family(text):
    value = (text or '').lower()
    for family, keywords in TITLE_FAMILIES.items():
        if any(k in value for k in keywords):
            return family
    return None


def _salary_range(text):
    nums = [int(n) for n in re.findall(r'\d+', text or '')]
    if not nums:
        return None
    if len(nums) >= 2:
        return min(nums[:2]), max(nums[:2])
    return nums[0], nums[0]


def _city_tokens(text):
    return [t for t in re.split(r'[\s/,，、（）()]+', text or '') if len(t) >= 2]


def calc_ai_rule_score(jd, resume):
    """硬规则评分：岗位方向 35 + 技能 20 + 城市 10 + 薪资 5 + 学历 5，基础分 25。"""
    score = 25
    reasons = []
    expect = (resume.expect_jd or '').strip()
    title = (jd.title or '').strip()
    expect_family = _title_family(expect)
    jd_family = _title_family(title)

    if expect_family and jd_family == expect_family:
        score += 35
        reasons.append('岗位方向匹配')
    elif expect and (expect in title or title in expect):
        score += 35
        reasons.append('期望岗位匹配')
    elif expect_family and jd_family:
        score -= 20
        reasons.append('岗位方向不一致')
    else:
        work_titles = []
        try:
            work_titles = [w.get('title', '') for w in (resume.works or []) if isinstance(w, dict)]
        except (AttributeError, TypeError):
            pass
        if jd_family and any(_title_family(t) == jd_family for t in work_titles):
            score += 30
            reasons.append('与过往职位匹配')

    skills = jd.skills if isinstance(jd.skills, list) else []
    if skills:
        hits = [s for s in skills if str(s) and str(s) in build_ai_resume_text(resume)]
        if hits:
            score += int(20 * len(hits) / len(skills))
            reasons.append('技能命中%d项' % len(hits))

    cities = _city_tokens(resume.intention_city)
    if cities and any(c in (jd.location or '') for c in cities):
        score += 10
        reasons.append('工作地点符合意向')
    elif cities:
        score -= 5
        reasons.append('地点不符意向')

    expect_salary = _salary_range(resume.expect_salary)
    jd_salary = _salary_range(jd.salary) or (
        (jd.salary_min, jd.salary_max) if jd.salary_min and jd.salary_max else None
    )
    if expect_salary and jd_salary:
        if expect_salary[0] <= jd_salary[1] and jd_salary[0] <= expect_salary[1]:
            score += 5
            reasons.append('薪资符合预期')
        else:
            score -= 5
            reasons.append('薪资超出预期')

    if resume.education and jd.education:
        levels = ['高中', '中专', '大专', '本科', '硕士', '博士']
        mine = next((i for i, l in enumerate(levels) if l in resume.education), None)
        need = next((i for i, l in enumerate(levels) if l in jd.education), None)
        if mine is not None and need is not None:
            if mine >= need:
                score += 5
                reasons.append('学历符合要求')
            else:
                score -= 5
                reasons.append('学历低于要求')
    return max(0, min(100, score)), '；'.join(reasons) or '综合条件匹配'


def _match_level(score):
    if score >= 80:
        return '高度匹配'
    if score >= 60:
        return '较匹配'
    if score >= 40:
        return '部分匹配'
    return '匹配度低'


def rank_ai_search_jds(jds, resume, index_scores=None):
    """多信号加权排序，文本/向量信号复用统一索引分数。

    index_scores 为 search_jds_by_index 的结果，其中：
    - text_score 为统一索引的 BM25 分（0-1，与简历搜索一致）；
    - vector_score 为已校准的 0-1 值，直接复用，不再二次校准。
    """
    degrade = []
    index_scores = index_scores or {}
    texts = [build_ai_search_jd_text(j) for j in jds]
    rerank_scores = rerank_documents(build_ai_resume_text(resume), texts)
    if rerank_scores is None:
        degrade.append('Rerank 模型不可用，已使用其余信号评分')
        rerank_scores = []

    rule_scores = {}
    for jd in jds:
        rule_scores[jd.id] = calc_ai_rule_score(jd, resume)

    weight_map = {
        'llm': LLM_WEIGHT, 'rerank': RERANK_WEIGHT,
        'vector': VECTOR_WEIGHT, 'rule': RULE_WEIGHT, 'bm25': BM25_WEIGHT,
    }

    def _bm25_of(jd_id):
        return index_scores.get(jd_id, {}).get('text_score', 0.0) or 0.0

    def _vector_of(jd_id):
        return index_scores.get(jd_id, {}).get('vector_score')

    # 先用非 LLM 信号做初排，只让 LLM 精筛靠前岗位，避免长批次调用超时
    def _pre_score(index, jd):
        available = {
            'rerank': RERANK_WEIGHT, 'vector': VECTOR_WEIGHT,
            'rule': RULE_WEIGHT, 'bm25': BM25_WEIGHT,
        }
        rr = rerank_scores[index] if index < len(rerank_scores) else None
        values = {}
        if rr is not None:
            values['rerank'] = max(0.0, min(1.0, float(rr)))
        calibrated = _vector_of(jd.id)
        if calibrated is not None:
            values['vector'] = calibrated
        values['rule'] = rule_scores[jd.id][0] / 100.0
        values['bm25'] = _bm25_of(jd.id)
        return sum(available[k] * v for k, v in values.items()) / sum(available[k] for k in values)

    preliminary = sorted(
        ((jd, _pre_score(i, jd)) for i, jd in enumerate(jds)),
        key=lambda x: x[1], reverse=True,
    )
    llm_jds = [jd for jd, _ in preliminary[:LLM_SCORE_TOP]]
    llm_scores = llm_score_jds(resume, llm_jds) if llm_jds else None
    if llm_scores is None:
        degrade.append('LLM 提示词评分不可用，已使用规则与语义评分')

    items = []
    for i, jd in enumerate(jds):
        signals = {}
        if llm_scores and jd.id in llm_scores:
            signals['llm'] = llm_scores[jd.id]['score'] / 100.0
        rr = rerank_scores[i] if i < len(rerank_scores) else None
        if rr is not None:
            signals['rerank'] = max(0.0, min(1.0, float(rr)))
        calibrated = _vector_of(jd.id)
        if calibrated is not None:
            signals['vector'] = calibrated
        signals['rule'] = rule_scores[jd.id][0] / 100.0
        bm25 = _bm25_of(jd.id)
        signals['bm25'] = bm25

        total_weight = sum(weight_map[key] for key in signals)
        score = round(sum(weight_map[key] * value for key, value in signals.items()) / total_weight * 100)
        rule_score, rule_reason = rule_scores[jd.id]
        llm_reason = llm_scores[jd.id]['reason'] if llm_scores and jd.id in llm_scores else ''
        details = [llm_reason or rule_reason]
        if calibrated is not None:
            details.append('语义相似度 %d%%' % round(calibrated * 100))
        if bm25 >= 0.3:
            details.append('关键词匹配 %d%%' % round(bm25 * 100))
        reason = 'AI 综合匹配（%s）：%s' % (_match_level(score), '；'.join(details))
        items.append((jd, max(0, min(100, score)), reason))
    items.sort(key=lambda x: x[1], reverse=True)
    items = [item for item in items if item[1] >= MIN_MATCH_SCORE]
    return items, '；'.join(degrade)


# ------------------------------ 任务编排 ------------------------------

def _report_stage(report, stage_config):
    stage, progress, tip = stage_config
    report(status='running', stage=stage, progress=progress, stage_tip=tip)


def run_ai_search_jd_pipeline(user, report):
    """执行完整 AI 求职管线，进度与结果只写回内存任务，不做持久化。"""
    from ats.models import Jd, Resume

    degrade_reason = ''
    try:
        resume = Resume.objects.filter(user=user).first()
        if not resume:
            raise ValueError('简历不存在')

        _report_stage(report, AI_SEARCH_JD_STAGES[0])

        # 统一索引检索 + 召回（BM25/向量与 HR 简历搜索共用同一套组件）
        _report_stage(report, AI_SEARCH_JD_STAGES[1])
        all_jds = list(Jd.objects.filter(status='0'))
        index_scores, semantic_available = search_jds_by_index(
            resume, jd_ids=[jd.id for jd in all_jds]
        )
        jd_ids, used_vector, _ = recall_ai_search_jds(resume, index_scores=index_scores)
        if not used_vector:
            degrade_reason = '语义索引不可用，已按求职意向与文本匹配召回'

        # 过滤
        _report_stage(report, AI_SEARCH_JD_STAGES[2])
        candidates = filter_ai_search_jds(jd_ids, user)

        # 匹配排序（索引文本分 + 索引向量分 + Rerank + LLM + 规则）
        _report_stage(report, AI_SEARCH_JD_STAGES[3])
        ranked, rank_degrade = rank_ai_search_jds(
            candidates, resume, index_scores=index_scores
        )
        if rank_degrade:
            degrade_reason = '；'.join(filter(None, [degrade_reason, rank_degrade]))

        # 整理结果
        _report_stage(report, AI_SEARCH_JD_STAGES[4])
        results = [
            {
                'id': idx,
                'jd': jd.id,
                'jd_title': jd.title or '',
                'jd_salary': jd.salary or '',
                'jd_location': jd.location or '',
                'match_score': score,
                'match_reason': reason,
            }
            for idx, (jd, score, reason) in enumerate(ranked, start=1)
        ]
        report(status='done', progress=100, stage='done', stage_tip=AI_SEARCH_JD_FINISH_TIP,
               degrade_reason=degrade_reason, error_msg='', results=results)
        return results
    except Exception as exc:
        report(status='failed', error_msg=str(exc),
               stage_tip='生成失败，请重试或完善简历后再次尝试',
               degrade_reason=degrade_reason)
        logger.exception('AI 求职任务失败: %s', exc)
        return []
