"""时间相关工具函数。"""

import datetime
import time


def get_timestamp():
    """返回当前毫秒级时间戳"""
    return round(time.time() * 1000)


def getWeekDays():
    """返回近一周的日期列表（由早到晚）"""
    today = datetime.datetime.now()
    offsets = range(7)
    days = [(today - datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in offsets]
    days.reverse()
    return days


def get_monday():
    """返回本周周一的日期"""
    current = datetime.datetime.now()
    monday = current - datetime.timedelta(days=current.weekday())
    return monday.strftime('%Y-%m-%d')
