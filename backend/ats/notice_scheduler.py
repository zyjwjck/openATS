"""系统通知定时调度：每 30 秒检查一次 pending 通知，到时间后自动标记为已发送。"""
import logging
import threading
from django.utils import timezone
from ats.models import SystemNotice

logger = logging.getLogger(__name__)


def dispatch_due_notices():
    """标记到期的 pending 通知为已发送。返回处理条数。"""
    now = timezone.now()
    due = SystemNotice.objects.filter(
        is_pending=True, send_time__lte=now
    )
    count = due.update(is_pending=False)
    if count:
        logger.info('定时通知调度：标记 %d 条通知为已发送', count)
    return count


class NoticeScheduler:
    """后台线程：每 30 秒检查一次到期通知。"""

    def __init__(self, interval_seconds=30):
        self.interval = interval_seconds
        self._thread = None
        self._stop = threading.Event()

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name='notice-scheduler')
        self._thread.start()
        logger.info('系统通知调度线程已启动（间隔 %ds）', self.interval)

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _run(self):
        while not self._stop.is_set():
            try:
                dispatch_due_notices()
            except Exception:
                logger.exception('通知调度异常')
            self._stop.wait(self.interval)


_scheduler_instance = None


def get_scheduler():
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = NoticeScheduler()
    return _scheduler_instance


def start_scheduler():
    get_scheduler().start()


def stop_scheduler():
    get_scheduler().stop()