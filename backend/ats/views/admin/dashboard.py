from django.db.models import Count, Avg, Q
from django.db import connection
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from rest_framework.decorators import api_view
from rest_framework import VERSION as DRF_VERSION

from ats.handler import APIResponse
from ats.models import (
    User, JobSeeker, Jd, Company, Submit, MatchResult, Resume,
    Label, Classification, Communication, LoginLog,
)
import psutil
import sys
import platform
import socket
import django
import time


@api_view(['GET'])
def dashboard_count(request):
    # 基础总数
    data = {
        'userCount': User.objects.count(),
        'jdCount': Jd.objects.count(),
        'companyCount': Company.objects.count(),
        'submitCount': Submit.objects.count(),
        'resumeCount': Resume.objects.count(),
        'matchCount': MatchResult.objects.count(),
        'communicationCount': Communication.objects.count(),
        'labelCount': Label.objects.count(),
        'classificationCount': Classification.objects.count(),
    }

    # 用户构成：管理员(1/3) 与 HR(2)
    data['adminCount'] = User.objects.filter(role__in=['1', '3']).count()
    data['hrCount'] = User.objects.filter(role='2').count()

    # 岗位状态：上架(0) / 下架(1)
    jd_status = {row['status']: row['n'] for row in
                  Jd.objects.values('status').annotate(n=Count('id'))}
    data['jdOnline'] = jd_status.get('0', 0)
    data['jdOffline'] = jd_status.get('1', 0)

    # 岗位招聘类型分布（全职/兼职/实习等）
    data['jdTypeDist'] = [
        {'name': row['jd_type'] or '未分类', 'value': row['n']}
        for row in Jd.objects.values('jd_type').annotate(n=Count('id'))
    ]

    # 求职者入职状态分布
    employment = {row['employment_status']: row['n'] for row in
                  JobSeeker.objects.values('employment_status').annotate(n=Count('id'))}
    data['employmentDist'] = [
        {'name': '未入职', 'value': employment.get('0', 0)},
        {'name': '已入职', 'value': employment.get('1', 0)},
        {'name': '已离职', 'value': employment.get('2', 0)},
    ]

    # 人岗匹配：AI 完成数、平均综合分（1-5）、匹配等级分布（换算百分比）
    done_match = MatchResult.objects.filter(status='done')
    data['matchDoneCount'] = done_match.count()
    avg_score = done_match.aggregate(avg=Avg('overall_score'))['avg'] or 0
    data['matchAvgScore'] = round(float(avg_score) / 5 * 100, 1)  # 百分比，与列表一致
    data['matchHigh'] = sum(1 for m in done_match if (m.overall_score or 0) / 5 * 100 >= 80)
    data['matchMid'] = sum(1 for m in done_match
                           if 60 <= (m.overall_score or 0) / 5 * 100 < 80)
    data['matchLow'] = sum(1 for m in done_match if 0 < (m.overall_score or 0) / 5 * 100 < 60)

    # 近 7 天新增趋势（岗位 / 投递）
    today = timezone.now().date()
    trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        trend.append({
            'date': day.strftime('%m-%d'),
            'jd': Jd.objects.filter(create_time__date=day).count(),
            'submit': Submit.objects.filter(create_time__date=day).count(),
        })
    data['trend'] = trend

    # 最近投递动态（含岗位、简历姓名、匹配分）
    recent = []
    for submit in Submit.objects.select_related('jd', 'resume', 'match_result').order_by('-create_time')[:6]:
        ai = getattr(submit, 'match_result', None)
        score = None
        if ai and ai.status == 'done' and ai.overall_score:
            score = round(float(ai.overall_score) / 5 * 100)
        recent.append({
            'id': submit.id,
            'jdTitle': submit.jd.title if submit.jd else '-',
            'resumeName': submit.resume.name if submit.resume else '-',
            'score': score,
            'createTime': submit.create_time.strftime('%Y-%m-%d %H:%M') if submit.create_time else '',
        })
    data['recentSubmits'] = recent

    # 登录次数（用于概览角标）
    data['loginCount'] = LoginLog.objects.count()

    return APIResponse(code=0, msg='查询成功', data=data)


def _format_uptime(seconds):
    """把秒数格式化为「X天 Y小时 Z分」"""
    s = int(seconds)
    days, s = divmod(s, 86400)
    hours, s = divmod(s, 3600)
    minutes, _ = divmod(s, 60)
    parts = []
    if days > 0:
        parts.append('%dd' % days)
    if hours > 0:
        parts.append('%dh' % hours)
    if minutes > 0:
        parts.append('%dm' % minutes)
    return ' '.join(parts) if parts else '0m'


@api_view(['GET'])
def dashboard_sys_info(request):
    cpu_percent = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    boot_time = psutil.boot_time()
    uptime_sec = int(time.time() - boot_time)

    # 磁盘挂载点/文件系统需从 disk_partitions 获取（disk_usage 不含这两个属性）
    disk_mount, disk_fstype = '/', ''
    try:
        for part in psutil.disk_partitions():
            if part.mountpoint == '/' or part.mountpoint.startswith('C:'):
                disk_mount = part.mountpoint
                disk_fstype = part.fstype
                break
    except Exception:
        pass

    data = {
        # --- 系统负载 ---
        'cpu': cpu_percent,
        'cpuCount': psutil.cpu_count(logical=True),
        'memUsed': mem.used,
        'memTotal': mem.total,
        'memPercent': mem.percent,
        'memAvail': mem.available,
        'diskUsed': disk.used,
        'diskTotal': disk.total,
        'diskPercent': disk.percent,
        'diskMount': disk_mount,
        'diskFstype': disk_fstype,
        'processCount': len(psutil.pids()),
        # --- 服务器信息 ---
        'os': platform.platform(),
        'hostname': socket.gethostname(),
        'pythonVersion': sys.version.split()[0],
        'djangoVersion': django.get_version(),
        'drfVersion': DRF_VERSION,
        'database': connection.settings_dict.get('ENGINE', '').rsplit('.', 1)[-1],
        'serverTime': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
        'serverUptime': _format_uptime(uptime_sec),
        'installedApps': '; '.join(settings.INSTALLED_APPS),
    }
    return APIResponse(code=0, msg='查询成功', data=data)
