"""统一搜索索引服务：简历与岗位共用 BM25 + 向量索引。

索引数据落库到 b_search_document / b_search_term_stats，业务保存时增量更新，
检索时直接读取预计算的字段词频与向量，避免每次搜索重新分词和调用 embedding。
"""
import hashlib
import json
import logging
import math
import os
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(PROJECT_ROOT / 'agent'), str(PROJECT_ROOT / 'backend')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from ai_search_jd_engine import (
    _bm25_tokens,
    build_ai_resume_text,
    build_ai_search_jd_text,
    build_bm25_jd_fields,
    build_bm25_resume_fields,
    calibrated_vector_score,
    cosine_similarity,
    embed_texts,
)
from ai_model_config import load_config

logger = logging.getLogger(__name__)

TOKENIZER_VERSION = 'bm25-v2'
K1 = 1.5
B = 0.75

FIELD_CONFIG = {
    'resume': {
        'weights': {
            'name': 2.5, 'title': 3.0, 'classification': 2.0, 'skills': 2.5,
            'responsibilities': 1.2, 'requirements': 1.0,
            'education': 0.8, 'school': 1.0, 'work_expe': 0.5,
            'location': 0.8, 'salary': 0.5, 'contact': 0.6,
        },
        'labels': {
            'name': '姓名匹配', 'title': '岗位方向匹配', 'classification': '岗位方向匹配',
            'skills': '技能标签匹配', 'responsibilities': '项目经历匹配',
            'requirements': '工作经历匹配', 'education': '学历匹配',
            'school': '院校匹配', 'work_expe': '公司经历匹配', 'location': '期望城市匹配',
            'salary': '薪资匹配', 'contact': '联系方式匹配',
        },
    },
    'jd': {
        'weights': {
            'title': 3.0, 'classification': 2.0, 'skills': 2.0,
            'responsibilities': 1.0, 'requirements': 1.0,
            'education': 0.5, 'work_expe': 0.5,
            'location': 0.3, 'salary': 0.3,
        },
        'labels': {
            'title': '岗位名称匹配', 'classification': '岗位分类匹配',
            'skills': '技能要求匹配', 'responsibilities': '岗位职责匹配',
            'requirements': '任职要求匹配', 'education': '学历要求匹配',
            'work_expe': '经验要求匹配', 'location': '工作地点匹配',
            'salary': '薪资范围匹配',
        },
    },
}

def _current_model_name():
    try:
        config = load_config('embedding') or {}
        return config.get('model') or ''
    except Exception as exc:
        logger.warning('读取 Embedding 模型配置失败: %s', exc)
        return ''


def _build_source_data(entity_type, obj):
    """返回 (search_text, {field: Counter(token)})。"""
    if entity_type == 'resume':
        text = build_ai_resume_text(obj)
        raw_fields = build_bm25_resume_fields(obj)
    elif entity_type == 'jd':
        text = build_ai_search_jd_text(obj)
        raw_fields = build_bm25_jd_fields(obj)
    else:
        raise ValueError('未知索引实体类型: %s' % entity_type)
    tokenized = {
        field: dict(Counter(_bm25_tokens(value)))
        for field, value in raw_fields.items()
    }
    return text, tokenized


def _content_hash(text, tokenized):
    payload = json.dumps(tokenized, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256((text + '\n' + payload).encode('utf-8')).hexdigest()


def _apply_term_stats(entity_type, old_fields, new_fields):
    """增量维护文档频率；新增 term 加一、移除 term 减一并清理零值。"""
    from django.db.models import F
    from ats.models import SearchTermStats

    old_pairs = {(field, term) for field, tf in old_fields.items() for term in tf}
    new_pairs = {(field, term) for field, tf in new_fields.items() for term in tf}
    added = new_pairs - old_pairs
    removed = old_pairs - new_pairs

    for field, term in added:
        row, _ = SearchTermStats.objects.get_or_create(
            entity_type=entity_type, field=field, term=term, defaults={'df': 1}
        )
        if row.df < 1:
            SearchTermStats.objects.filter(pk=row.pk).update(df=1)
    for field, term in removed:
        SearchTermStats.objects.filter(
            entity_type=entity_type, field=field, term=term
        ).update(df=F('df') - 1)
        SearchTermStats.objects.filter(
            entity_type=entity_type, field=field, term=term, df__lte=0
        ).delete()


def index_document(entity_type, obj, embed=True):
    """插入或更新单条索引；内容未变化时直接返回现有记录。"""
    from ats.models import SearchDocument

    if os.environ.get('SKIP_SEARCH_INDEX') == '1':
        return None

    object_id = int(obj.pk)
    text, tokenized = _build_source_data(entity_type, obj)
    digest = _content_hash(text, tokenized)
    model_name = _current_model_name() if embed else ''

    existing = SearchDocument.objects.filter(
        entity_type=entity_type, object_id=object_id
    ).first()
    if existing and existing.content_hash == digest \
            and existing.tokenizer_version == TOKENIZER_VERSION \
            and (not embed or existing.model_name == model_name):
        if not existing.is_active:
            SearchDocument.objects.filter(pk=existing.pk).update(is_active=True)
            existing.is_active = True
        return existing

    vector = []
    if embed:
        embedded = embed_texts([text]) if text.strip() else None
        if embedded:
            vector = embedded[0]
        elif existing:
            vector = existing.vector or []

    field_lengths = {field: sum(tf.values()) for field, tf in tokenized.items()}
    defaults = {
        'search_text': text,
        'bm25_fields': tokenized,
        'field_lengths': field_lengths,
        'vector': vector,
        'model_name': model_name,
        'content_hash': digest,
        'tokenizer_version': TOKENIZER_VERSION,
        'is_active': True,
    }
    document, _ = SearchDocument.objects.update_or_create(
        entity_type=entity_type, object_id=object_id, defaults=defaults
    )
    _apply_term_stats(entity_type, existing.bm25_fields if existing else {}, tokenized)
    return document


def remove_document(entity_type, object_id):
    """删除索引并扣减词项统计。"""
    from ats.models import SearchDocument

    document = SearchDocument.objects.filter(
        entity_type=entity_type, object_id=object_id
    ).first()
    if not document:
        return
    _apply_term_stats(entity_type, document.bm25_fields or {}, {})
    document.delete()


def _ensure_indexes(entity_type, allowed_ids, documents, model):
    """为缺少索引的历史数据补建索引（不阻塞首轮打分）。"""
    existing_ids = {doc.object_id for doc in documents}
    missing_ids = [oid for oid in allowed_ids if oid not in existing_ids]
    if not missing_ids:
        return documents

    objects = {obj.pk: obj for obj in model.objects.filter(pk__in=missing_ids)}
    created = []
    for object_id in missing_ids:
        obj = objects.get(object_id)
        if obj:
            document = index_document(entity_type, obj, embed=False)
            if document:
                created.append(document)
    return documents + created


def _bm25_scores(entity_type, query_text, documents):
    """预计算字段词频 + 持久化 DF 的 BM25 打分，返回 {object_id: {'score', 'reasons'}}。"""
    from ats.models import SearchTermStats

    config = FIELD_CONFIG[entity_type]
    weights = config['weights']
    labels = config['labels']
    query_tokens = set(_bm25_tokens(query_text))
    if not query_tokens or not documents:
        return {}

    n = len(documents)
    avg_lengths = {}
    for field in weights:
        total = sum((doc.field_lengths or {}).get(field, 0) for doc in documents)
        avg_lengths[field] = max(1, total / n)

    term_df = {}
    stats = SearchTermStats.objects.filter(
        entity_type=entity_type, field__in=list(weights), term__in=list(query_tokens)
    )
    for row in stats:
        term_df[(row.field, row.term)] = row.df

    scores = {}
    for document in documents:
        fields = document.bm25_fields or {}
        lengths = document.field_lengths or {}
        total = 0.0
        reasons = set()
        for field, weight in weights.items():
            tf = fields.get(field) or {}
            length = lengths.get(field, 0)
            if not length:
                continue
            normalizer = K1 * (1 - B + B * length / avg_lengths[field])
            for term in query_tokens:
                frequency = tf.get(term, 0)
                if not frequency:
                    continue
                df = term_df.get((field, term), 0)
                idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
                total += weight * idf * frequency * (K1 + 1) / (frequency + normalizer)
                reasons.add(labels.get(field, field))
        if total > 0:
            scores[document.object_id] = {'score': total, 'reasons': sorted(reasons)}

    highest = max((item['score'] for item in scores.values()), default=0)
    if highest > 0:
        for item in scores.values():
            item['score'] = min(1.0, item['score'] / highest)
    return scores


def search_documents(entity_type, query_text, allowed_ids=None, mode='hybrid'):
    """统一检索入口。

    返回 (scores, semantic_available)；scores 为
    {object_id: {'score', 'text_score', 'vector_score', 'reasons'}}。
    """
    from ats.models import Jd, Resume, SearchDocument

    if not query_text or not query_text.strip():
        return {}, False

    documents = SearchDocument.objects.filter(entity_type=entity_type, is_active=True)
    if allowed_ids is None:
        documents = list(documents)
    else:
        allowed_ids = [int(item) for item in allowed_ids]
        if not allowed_ids:
            return {}, False
        documents = list(documents.filter(object_id__in=allowed_ids))
        model = Resume if entity_type == 'resume' else Jd
        documents = _ensure_indexes(entity_type, allowed_ids, documents, model)

    if not documents:
        return {}, False

    text_scores = _bm25_scores(entity_type, query_text, documents)
    vector_scores = {}
    semantic_available = False
    if mode in ('hybrid', 'semantic'):
        embedded = embed_texts([query_text])
        if embedded:
            query_vector = embedded[0]
            semantic_available = True
            model_name = _current_model_name()
            for document in documents:
                vector = document.vector or []
                if not vector or (document.model_name and model_name and document.model_name != model_name):
                    continue
                calibrated = calibrated_vector_score(cosine_similarity(query_vector, vector))
                if calibrated is not None:
                    vector_scores[document.object_id] = calibrated

    results = {}
    for document in documents:
        text_item = text_scores.get(document.object_id, {})
        text_score = text_item.get('score', 0.0)
        vector_score = vector_scores.get(document.object_id)
        reasons = list(text_item.get('reasons', []))
        if vector_score is not None and vector_score >= 0.6:
            reasons.append('语义相似')

        if mode == 'text':
            score = text_score
        elif mode == 'semantic':
            score = text_score if vector_score is None else vector_score
        elif semantic_available:
            score = text_score * 0.55 + (vector_score or 0.0) * 0.45
        else:
            score = text_score

        results[document.object_id] = {
            'score': score,
            'text_score': text_score,
            'vector_score': vector_score,
            'reasons': reasons,
        }
    return results, semantic_available


def rebuild_all(embed=True):
    """全量重建简历与岗位索引（管理命令 / 初始化脚本调用）。"""
    from ats.models import Jd, Resume, SearchDocument, SearchTermStats

    SearchDocument.objects.all().delete()
    SearchTermStats.objects.all().delete()

    counts = {'resume': 0, 'jd': 0}
    for entity_type, model in (('resume', Resume), ('jd', Jd)):
        for obj in model.objects.all().iterator():
            index_document(entity_type, obj, embed=embed)
            counts[entity_type] += 1
    return counts
