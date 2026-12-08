"""批量重建搜索索引：一次 Embedding API 调用处理多条，大幅加速。

用法：python rebuild_search_index_batch.py
与 manage.py rebuild_search_index 等价，但将文本分批送入外部 Embedding 模型。
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(PROJECT_ROOT / 'agent'), str(PROJECT_ROOT / 'backend')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.db import transaction
from ats.models import Jd, Resume, SearchDocument, SearchTermStats
from agent.search_index_service import (
    _build_source_data, _content_hash, _apply_term_stats,
    _current_model_name, TOKENIZER_VERSION,
)
from agent.ai_search_jd_engine import embed_texts

BATCH_SIZE = 32


def collect_items():
    items = []
    for entity_type, model in (('resume', Resume), ('jd', Jd)):
        for obj in model.objects.all().iterator():
            text, tokenized = _build_source_data(entity_type, obj)
            digest = _content_hash(text, tokenized)
            items.append({
                'entity_type': entity_type,
                'object_id': int(obj.pk),
                'text': text,
                'tokenized': tokenized,
                'digest': digest,
            })
    return items


def main():
    print('清空旧索引...')
    SearchDocument.objects.all().delete()
    SearchTermStats.objects.all().delete()

    print('构建源数据...')
    items = collect_items()
    print('共 %d 条（简历 %d / 岗位 %d）' % (
        len(items),
        sum(1 for i in items if i['entity_type'] == 'resume'),
        sum(1 for i in items if i['entity_type'] == 'jd'),
    ))

    model_name = _current_model_name()
    print('Embedding 模型: %s' % model_name)

    # 批量调用 Embedding API
    for start in range(0, len(items), BATCH_SIZE):
        batch = items[start:start + BATCH_SIZE]
        texts = [i['text'] for i in batch]
        embedded = embed_texts(texts) if texts else None
        if embedded is None:
            print('  批次 %d-%d: Embedding 调用失败，向量置空' % (start, start + len(batch)))
            embedded = [[] for _ in batch]
        else:
            print('  批次 %d-%d: 成功生成 %d 个向量' % (start, start + len(batch), len(embedded)))

        with transaction.atomic():
            for i, vector in zip(batch, embedded):
                tokenized = i['tokenized']
                field_lengths = {f: sum(tf.values()) for f, tf in tokenized.items()}
                SearchDocument.objects.update_or_create(
                    entity_type=i['entity_type'], object_id=i['object_id'],
                    defaults={
                        'search_text': i['text'],
                        'bm25_fields': tokenized,
                        'field_lengths': field_lengths,
                        'vector': vector,
                        'model_name': model_name,
                        'content_hash': i['digest'],
                        'tokenizer_version': TOKENIZER_VERSION,
                        'is_active': True,
                    },
                )
                _apply_term_stats(i['entity_type'], {}, tokenized)

    print('索引重建完成：SearchDocument=%d, SearchTermStats=%d' % (
        SearchDocument.objects.count(), SearchTermStats.objects.count(),
    ))


if __name__ == '__main__':
    main()
