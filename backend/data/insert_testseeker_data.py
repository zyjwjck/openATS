"""完善 testseeker1 / testseeker2 的用户资料与简历数据。"""
import os
import sys
from pathlib import Path

if __package__ in (None, '') and 'django' not in sys.modules:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    import django
    django.setup()

from ats.models import JobSeeker, Resume

# ── testseeker1：后端开发工程师 ──
JS1 = JobSeeker.objects.get(id=1)
JS1.nickname = '李明的简历'
JS1.email = 'liming@email.com'
JS1.mobile = '13900139001'
JS1.gender = 'M'
JS1.description = '3年后端开发经验，熟悉微信支付/电商支付领域，熟悉分布式架构与微服务。'
JS1.save()

resume1, _ = Resume.objects.update_or_create(
    user=JS1,
    defaults={
        'name': '李明',
        'sex': '男',
        'birthday': '1996-03',
        'education': '本科',
        'school': '浙江大学',
        'email': 'liming@email.com',
        'mobile': '13900139001',
        'intention_city': '广东省 / 深圳',
        'expect_salary': '20-35',
        'expect_jd': '后端开发工程师,Java开发工程师',
        'educations': [
            {'school': '浙江大学', 'major': '计算机科学与技术', 'degree': '本科', 'full_time': '是', 'start': '2014-09', 'end': '2018-06'},
        ],
        'works': [
            {
                'company': '深圳市腾讯计算机系统有限公司',
                'title': '后端开发工程师',
                'start': '2018-07',
                'end': '2023-08',
                'desc': (
                    '负责微信支付核心交易链路的开发与维护，日均处理数千万笔交易（情境）。'
                    '承担支付网关高并发与分布式一致性保障任务（任务）。'
                    '重构核心支付模块，引入分布式事务框架 Seata，优化缓存策略与连接池配置（行动）。'
                    '将单笔支付接口响应时间从 800ms 降至 150ms，系统吞吐量提升 3 倍（结果）。'
                ),
            },
            {
                'company': '杭州字节跳动科技有限公司',
                'title': '高级后端开发工程师',
                'start': '2023-09',
                'end': '2026-11',
                'desc': (
                    '负责抖音电商订单系统的架构设计与核心模块开发，日均处理订单超 500 万（情境）。'
                    '承担订单拆分与削峰填谷任务（任务）。'
                    '设计基于 Redis + RocketMQ 的异步订单处理架构，引入柔性削峰与本地消息表保证最终一致性（行动）。'
                    '订单处理延迟由 2s 降至 200ms，峰值 QPS 提升 5 倍，系统可用性达 99.99%（结果）。'
                ),
            },
        ],
        'projects': [
            {
                'name': '高性能支付网关系统',
                'role': '架构负责人',
                'start': '2021-01',
                'end': '2022-12',
                'desc': (
                    '原支付网关单点瓶颈，大促期间超时率超 5%（情境）。'
                    '负责从零设计高可用支付网关（任务）。'
                    '基于 Go + gRPC 重写核心链路，引入分库分表与多级缓存架构（行动）。'
                    '上线后大促零超时，接口 QPS 达 50000+，p99 延迟 < 50ms（结果）。'
                ),
            },
        ],
    },
)

# ── testseeker2：前端开发工程师 ──
JS2 = JobSeeker.objects.get(id=2)
JS2.nickname = '王芳的简历'
JS2.email = 'wangfang@email.com'
JS2.mobile = '13700137002'
JS2.gender = 'F'
JS2.description = '4年前端开发经验，熟悉 React/Vue 生态，具备中后台组件库建设经验。'
JS2.save()

resume2, _ = Resume.objects.update_or_create(
    user=JS2,
    defaults={
        'name': '王芳',
        'sex': '女',
        'birthday': '1997-08',
        'education': '本科',
        'school': '武汉大学',
        'email': 'wangfang@email.com',
        'mobile': '13700137002',
        'intention_city': '广东省 / 深圳',
        'expect_salary': '15-25',
        'expect_jd': '前端开发工程师,Web前端工程师',
        'educations': [
            {'school': '武汉大学', 'major': '软件工程', 'degree': '本科', 'full_time': '是', 'start': '2013-09', 'end': '2017-06'},
        ],
        'works': [
            {
                'company': '深圳前海微众银行股份有限公司',
                'title': '前端开发工程师',
                'start': '2017-07',
                'end': '2022-06',
                'desc': (
                    '负责网银核心系统前端开发，页面交互复杂、性能要求高（情境）。'
                    '承担核心交易页面的性能优化与交互改版任务（任务）。'
                    '引入 React 重构交易页面，采用懒加载与虚拟列表优化大数据量渲染（行动）。'
                    '首屏加载时间从 4.2s 降至 1.1s，关键交易路径交互响应 < 200ms（结果）。'
                ),
            },
            {
                'company': '广州网易计算机系统有限公司',
                'title': '高级前端开发工程师',
                'start': '2022-07',
                'end': '2026-11',
                'desc': (
                    '负责网易严选商城前端架构升级与组件库建设（情境）。'
                    '承担中后台组件库从 0 到 1 的搭建任务（任务）。'
                    '基于 TypeScript + Vite 搭建企业级组件库，内置 40+ 业务组件与主题定制能力（行动）。'
                    '组件复用率提升 60%，开发效率提升 40%，团队前后端协作成本显著降低（结果）。'
                ),
            },
        ],
        'projects': [
            {
                'name': '企业级组件库平台',
                'role': '技术负责人',
                'start': '2021-03',
                'end': '2022-06',
                'desc': (
                    '项目早期开发效率低，重复造轮子现象严重（情境）。'
                    '负责搭建前端组件库体系（任务）。'
                    '统一组件架构，引入 Storybook 与自动化文档，建立设计 Token 系统（行动）。'
                    '组件复用率从 30% 提升至 75%，新页面开发周期缩短 50%（结果）。'
                ),
            },
        ],
    },
)

print(f'testseeker1 (id={JS1.id}): profile=nickname={JS1.nickname}, email={JS1.email}, mobile={JS1.mobile}, gender={JS1.gender}')
print(f'      resume: name={resume1.name}, school={resume1.school}, works={len(resume1.works)}, projects={len(resume1.projects)}')
print(f'testseeker2 (id={JS2.id}): profile=nickname={JS2.nickname}, email={JS2.email}, mobile={JS2.mobile}, gender={JS2.gender}')
print(f'      resume: name={resume2.name}, school={resume2.school}, works={len(resume2.works)}, projects={len(resume2.projects)}')
print('Done.')