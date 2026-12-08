"""HR 全网简历检索引擎：多字段文本匹配 + 语义向量匹配。

复用 ai_search_jd_engine 的 embedding / 相似度 / BM25 分词能力，方向改为「查询条件 -> 简历」。
向量按简历持久化到 b_resume_embedding，首次检索时按需生成，避免每次重复调用 embedding 模型。
"""
import math

from ai_search_jd_engine import (
    _bm25_tokens,
    build_ai_resume_text,
    build_bm25_resume_fields,
    calibrated_vector_score,
    cosine_similarity,
    embed_texts,
)
from ai_model_config import load_config

BM25_FIELD_WEIGHTS = {
    'name': 2.5,
    'title': 3.0,
    'classification': 2.0,
    'skills': 2.5,
    'responsibilities': 1.2,
    'requirements': 1.0,
    'education': 0.8,
    'school': 1.0,
    'work_expe': 0.5,
    'location': 0.8,
    'salary': 0.5,
    'contact': 0.6,
}
FIELD_LABELS = {
    'name': '姓名匹配',
    'title': '岗位方向匹配',
    'classification': '岗位方向匹配',
    'skills': '技能标签匹配',
    'responsibilities': '项目经历匹配',
    'requirements': '工作经历匹配',
    'education': '学历匹配',
    'school': '院校匹配',
    'work_expe': '公司经历匹配',
    'location': '期望城市匹配',
    'salary': '薪资匹配',
    'contact': '联系方式匹配',
}
K1 = 1.5
B = 0.75


def build_query_text(params):
    """把检索条件拼成用于 embedding 与 BM25 的查询文本。"""
    # 文本+相似度检索仅用 keyword：索引已覆盖简历全部字段，
    # expect_jd / intention_city / skill / expect_salary 等由筛选条件负责硬过滤。
    keyword = str(params.get('keyword') or '').strip()
    return keyword


def compute_bm25_scores(query_text, resumes):
    """字段加权 BM25，返回 {resume_id: {'score': 0-1, 'reasons': [...]}}。"""
    tokens = _bm25_tokens(query_text)
    if not tokens or not resumes:
        return {}
    query_tokens = set(tokens)
    docs = []
    for resume in resumes:
        fields = build_bm25_resume_fields(resume)
        docs.append((resume, {name: _bm25_tokens(fields.get(name, ''))
                              for name in BM25_FIELD_WEIGHTS}))

    count = len(docs)
    averages = {}
    for name in BM25_FIELD_WEIGHTS:
        averages[name] = max(1, sum(len(d[name]) for _, d in docs) / count)

    document_frequency = {}
    for name in BM25_FIELD_WEIGHTS:
        for token in query_tokens:
            document_frequency[(name, token)] = sum(
                1 for _, d in docs if token in d[name]
            )

    results = {}
    for resume, doc in docs:
        total = 0.0
        reasons = set()
        for name, weight in BM25_FIELD_WEIGHTS.items():
            field_tokens = doc[name]
            length = len(field_tokens)
            if not length:
                continue
            for token in query_tokens:
                frequency = field_tokens.count(token)
                if not frequency:
                    continue
                matched = document_frequency[(name, token)]
                idf = math.log(1 + (count - matched + 0.5) / (matched + 0.5))
                denominator = frequency + K1 * (1 - B + B * length / averages[name])
                total += weight * idf * frequency * (K1 + 1) / denominator
                reasons.add(FIELD_LABELS.get(name, name))
        if total > 0:
            results[resume.id] = {'score': total, 'reasons': sorted(reasons)}

    highest = max((item['score'] for item in results.values()), default=0)
    if highest > 0:
        for item in results.values():
            item['score'] = min(1.0, item['score'] / highest)
    return results


def ensure_semantic_scores(query_text, resumes):
    """返回 ({resume_id: 0-1}, 是否可用)。向量缺失时按需生成并落库。"""
    if not query_text or not resumes:
        return {}, False
    from ats.models import ResumeEmbedding

    model_name = ''
    try:
        model_name = (load_config('embedding') or {}).get('model') or ''
    except Exception:
        pass

    vectors = {}
    records = ResumeEmbedding.objects.filter(
        resume_id__in=[resume.id for resume in resumes]
    )
    for record in records:
        if not record.vector:
            continue
        # 模型更换后旧向量不再直接复用
        if model_name and record.model_name and record.model_name != model_name:
            continue
        vectors[record.resume_id] = record.vector

    missing = [resume for resume in resumes if resume.id not in vectors]
    inputs = [query_text] + [build_ai_resume_text(resume) for resume in missing]
    embedded = embed_texts(inputs)
    if not embedded:
        return {}, False

    query_vector = embedded[0]
    for resume, vector in zip(missing, embedded[1:]):
        vectors[resume.id] = vector
        ResumeEmbedding.objects.update_or_create(
            resume=resume, defaults={'vector': vector, 'model_name': model_name}
        )

    scores = {}
    for resume in resumes:
        vector = vectors.get(resume.id)
        if not vector:
            continue
        similarity = cosine_similarity(query_vector, vector)
        calibrated = calibrated_vector_score(similarity)
        scores[resume.id] = calibrated if calibrated is not None else 0.0
    return scores, True
