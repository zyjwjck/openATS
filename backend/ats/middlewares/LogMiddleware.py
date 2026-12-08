# -*- coding:utf-8 -*-
import atexit
import json
import logging
import queue
import threading
import time

from django.db import connection
from django.utils.deprecation import MiddlewareMixin

from ats import utils
from ats.models import OpLog

logger = logging.getLogger(__name__)

_SENSITIVE_KEYS = {'password', 'token', 'admintoken', 'api_key', 'secret'}


def _request_summary(request):
    """生成请求参数摘要，过滤敏感字段与上传文件，供操作日志展示。"""
    parts = []
    query = request.META.get('QUERY_STRING', '')
    if query:
        parts.append('?' + query[:120])
    if request.method in ('POST', 'PUT', 'PATCH'):
        data = {}
        if request.POST:
            data = dict(request.POST)
        elif request.body and len(request.body) <= 8192:
            try:
                parsed = json.loads(request.body)
                if isinstance(parsed, dict):
                    data = parsed
            except (ValueError, UnicodeDecodeError):
                pass
        safe = {}
        for key, value in data.items():
            if str(key).lower() in _SENSITIVE_KEYS:
                continue
            text = str(value)
            if len(text) > 80:
                text = text[:80] + '…'
            safe[key] = text
        if safe:
            parts.append(str(safe)[:160])
    return ' '.join(parts)[:200]

# 队列只负责暂存，写库交给后台线程批量处理，避免阻塞请求。
_queue = queue.Queue(maxsize=5000)
_batch_size = 100
_flush_interval = 2.0
_worker = None
_worker_lock = threading.Lock()


def _flush(records):
    if not records:
        return
    try:
        OpLog.objects.bulk_create([OpLog(**item) for item in records], batch_size=_batch_size)
    except Exception:
        logger.exception('批量写入操作日志失败，本次丢弃 %d 条', len(records))
    finally:
        # 后台线程的数据库连接不会自动回收，用完主动关闭。
        connection.close()


def _worker_loop():
    buffer = []
    deadline = time.monotonic() + _flush_interval
    while True:
        try:
            record = _queue.get(timeout=max(0, deadline - time.monotonic()))
        except queue.Empty:
            if buffer:
                _flush(buffer)
                buffer = []
            deadline = time.monotonic() + _flush_interval
            continue
        if record is None:
            if buffer:
                _flush(buffer)
            return
        buffer.append(record)
        if len(buffer) >= _batch_size:
            _flush(buffer)
            buffer = []
            deadline = time.monotonic() + _flush_interval


def _ensure_worker():
    global _worker
    with _worker_lock:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_worker_loop, name='op-log-writer', daemon=True)
            _worker.start()


@atexit.register
def _shutdown_worker():
    try:
        _queue.put_nowait(None)
    except queue.Full:
        pass
    if _worker is not None:
        _worker.join(timeout=2)


class OpLogs(MiddlewareMixin):
    """记录每次请求的 URL、方法、IP 与耗时（异步批量写入）"""

    def process_request(self, request):
        # 用 request 保存状态，避免并发请求共用中间件实例导致数据串写。
        request._op_log_begin = time.time()
        utils.resolve_request_context(request)

    def process_response(self, request, response):
        begin = getattr(request, '_op_log_begin', None)
        if begin is None:
            return response
        context = utils.resolve_request_context(request)
        record = {
            're_url': request.path,
            're_method': request.method,
            're_ip': utils.get_ip(request),
            're_content': _request_summary(request),
            'access_time': str(round((time.time() - begin) * 1000))[:10],
            **context,
        }
        _ensure_worker()
        try:
            _queue.put_nowait(record)
        except queue.Full:
            # 日志写满时丢弃，绝不影响业务请求。
            pass
        return response
