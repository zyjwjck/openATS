"""插入/更新指定用户的简历数据（仿 insert_jds_data.py 风格）。

用法：
    python insert_resume_data.py            # 通过 manage.py shell < 本文件，或直接执行
    python insert_resume_data.py work123    # 指定用户名

说明：以用户名为键，存在则更新、不存在则创建，保证可重复执行不产生重复简历。
"""
import os
import sys
from pathlib import Path

# 允许独立运行（非 manage.py shell）时加载 Django
if __package__ in (None, '') and 'django' not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    import django
    django.setup()

from ats.models import JobSeeker, Resume

# ---- 目标用户 ----
USERNAME = 'work123'

# ---- 优化后的简历数据 ----
# 修正点：乱码姓名/学校/公司名、残缺手机号、乱码时间、重复占位符描述、
#         学历与时间线矛盾；工作/项目描述按 STAR 原则重写（情境-任务-行动-量化结果）。
RESUME_DATA = {
    'name': '陈明',
    'sex': '男',
    'birthday': '1995-06',
    'education': '硕士',
    'school': '华南理工大学',
    'email': 'chenming.work@email.com',
    'mobile': '13800138000',
    'intention_city': '广东省 / 深圳',
    'expect_salary': '20-30',
    'expect_jd': '后端开发工程师,Java开发工程师',
    'educations': [
        {
            'school': '华南理工大学',
            'major': '计算机科学与技术',
            'degree': '硕士',
            'full_time': '是',
            'start': '2018-09',
            'end': '2021-06',
        },
        {
            'school': '武汉理工大学',
            'major': '软件工程',
            'degree': '本科',
            'full_time': '是',
            'start': '2014-09',
            'end': '2018-06',
        },
    ],
    'works': [
        {
            'company': '腾讯科技（深圳）有限公司',
            'title': '后端开发工程师',
            'start': '2021-07',
            'end': '2023-08',
            'desc': (
                '所在业务线日活快速增长，原有订单系统在大促期间频繁超时（情境）。'
                '作为后端负责人承担订单服务性能与稳定性优化任务（任务）。'
                '主导梳理核心链路并完成服务拆分，引入 Redis 缓存与 Kafka 消息队列削峰，'
                '建立慢 SQL 治理与灰度发布机制（行动）。'
                '最终将接口平均响应时间由 1200ms 降至 280ms，系统可用性提升至 99.95%，'
                '支撑大促峰值 QPS 提升 3 倍（结果）。'
            ),
        },
        {
            'company': '字节跳动（深圳）',
            'title': '高级后端开发工程师',
            'start': '2023-09',
            'end': '2026-11',
            'desc': (
                '推荐系统数据规模扩大后，离线特征生产效率低、线上召回延迟高（情境）。'
                '负责特征平台重构与召回链路性能优化（任务）。'
                '设计基于 Flink 的实时特征计算方案，推动容器化部署与自动化回归测试，'
                '并牵头跨 3 个团队的技术方案评审与落地（行动）。'
                '使特征更新时效由 T+1 缩短至分钟级，召回接口 P99 延迟下降 45%，'
                '推荐转化率提升 12%（结果）。'
            ),
        },
    ],
    'projects': [
        {
            'name': '企业级招聘管理系统',
            'role': '后端负责人',
            'start': '2022-03',
            'end': '2023-06',
            'desc': (
                '公司原招聘流程分散在多个表格，HR 筛选简历耗时严重（情境）。'
                '负责从零搭建招聘管理系统，承担架构设计与核心模块开发（任务）。'
                '基于 Spring Boot + MySQL 设计职位、简历与面试 flow 模块，'
                '实现简历去重与关键词匹配，并输出可复用接口文档（行动）。'
                '系统上线后覆盖 5 个业务部门，简历筛选效率提升 60%，'
                '平均招聘周期由 21 天缩短至 13 天（结果）。'
            ),
        },
    ],
}

# ---- 校验 ----
assert RESUME_DATA['name'].strip(), '姓名不能为空'
assert len(RESUME_DATA['mobile']) == 11 and RESUME_DATA['mobile'].isdigit(), '手机号必须为 11 位数字'
for edu in RESUME_DATA['educations']:
    assert edu['degree'] in ('博士', '硕士', '本科', '大专'), f'学历不合法: {edu["degree"]}'
    assert edu['full_time'] in ('是', '否'), f'全日制取值不合法: {edu["full_time"]}'
    assert '-' in edu['start'] and '-' in edu['end'], f'教育时间格式不合法: {edu}'

# ---- 插入/更新 ----
user = JobSeeker.objects.filter(username=USERNAME).first()
if not user:
    raise SystemExit(f'用户 {USERNAME} 不存在，请先创建该求职者账号')

resume, created = Resume.objects.update_or_create(
    user=user,
    defaults={k: v for k, v in RESUME_DATA.items()},
)

action = '创建' if created else '更新'
print(f'[{action}] 简历 ID={resume.id} | 用户={USERNAME} | 姓名={resume.name}')
print(f'       手机={resume.mobile} | 邮箱={resume.email}')
print(f'       教育经历={len(resume.educations)} 段 | 工作经历={len(resume.works)} 段 | 项目经历={len(resume.projects)} 段')
for w in resume.works:
    print(f'       工作: {w["company"]} - {w["title"]} ({w["start"]} ~ {w["end"]})')
for p in resume.projects:
    print(f'       项目: {p["name"]} - {p["role"]}')
print('\n简历数据写入完成。')
