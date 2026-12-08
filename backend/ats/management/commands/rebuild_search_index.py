"""重建统一搜索索引（简历 + 岗位）。

用法：python manage.py rebuild_search_index [--no-embed]
首次上线或对存量数据补索引时执行；日常由保存信号增量维护。
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = '重建简历与岗位的 BM25 / 向量搜索索引'

    def add_arguments(self, parser):
        parser.add_argument(
            '--no-embed', action='store_true',
            help='只建 BM25 文本索引，不调用 Embedding 模型生成向量',
        )

    def handle(self, *args, **options):
        from agent.search_index_service import rebuild_all

        counts = rebuild_all(embed=not options['no_embed'])
        self.stdout.write(self.style.SUCCESS(
            '索引重建完成：简历 %d 条，岗位 %d 条' % (counts['resume'], counts['jd'])
        ))
