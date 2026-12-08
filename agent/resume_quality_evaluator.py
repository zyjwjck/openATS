"""
简历质量评估智能体（STAR 原则）

分析对象：求职者简历(Resume) 中工作/项目经历的表述质量。
评估框架：STAR 原则 —— Situation(情境) / Task(任务) / Action(行动) / Result(结果)。
输出：
  - STAR 四维度评分（1-5）与点评
  - 综合评分与质量等级（高 / 中 / 低）
  - 逐条优化建议（可执行、贴合 STAR）
实现：单次大模型调用输出全部结构化结果，避免后台线程长耗时问题。

提示词来源：后台「提示词配置」(PromptConfig 表) 的 star_* 维度，缺失则明确报错。
模型配置来源：后台「大模型配置」(ModelConfig) 的 llm 类型，回退 .env。

用法：
    python agent/resume_quality_evaluator.py <resume_id>            # 评估单条简历
    python agent/resume_quality_evaluator.py --force <resume_id>    # 强制重新评估
也可被 Django 调用：from agent.resume_quality_evaluator import evaluate_resume_quality
"""
import os
import sys
import json
import re
import logging
from pathlib import Path

logger = logging.getLogger("agent.resume_quality_evaluator")

# ---- 让脚本既能独立运行又能被 Django import ----
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SERVER_DIR = PROJECT_ROOT / 'backend'
for p in (str(SERVER_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / '.env')
except Exception:
    pass

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from agent.ai_model_config import load_config as load_model_config

# 提示词维度（与后台 PromptConfig 的 dimension 一致）
STAR_DIMENSIONS = ['star_situation', 'star_task', 'star_action', 'star_result']
STAR_SUMMARY_KEY = 'star_summary'
REQUIRED_PROMPT_KEYS = STAR_DIMENSIONS + [STAR_SUMMARY_KEY]

DIMENSION_LABELS = {
    'star_situation': '情境(S)',
    'star_task': '任务(T)',
    'star_action': '行动(A)',
    'star_result': '结果(R)',
    'star_summary': '综合评估',
}

SYSTEM_PROMPT = (
    "你是严谨的简历质量评估专家，精通 STAR 原则。"
    "只输出一个 JSON 对象，不要输出任何多余文字或 Markdown 解释。"
)


def _django_ready():
    import django
    from django.apps import apps as django_apps
    if not django_apps.ready:
        django.setup()


def _json_text(value):
    """把 JSON 字段（教育/工作/项目经历）转成可读文本。"""
    if not value:
        return ''
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except Exception:
            return value
    if isinstance(value, list):
        lines = []
        for item in value:
            if isinstance(item, dict):
                lines.append('、'.join(f"{k}:{v}" for k, v in item.items() if v not in (None, '')))
            else:
                lines.append(str(item))
        return '\n'.join(lines)
    return str(value)


def build_resume_text(resume):
    """把简历拼成供大模型阅读的文本，重点突出工作/项目经历。"""
    if not resume:
        return ''
    parts = [
        f"期望岗位：{resume.expect_jd or ''}",
        f"学历：{resume.education or ''}，毕业院校：{resume.school or ''}",
        "教育经历：\n" + (_json_text(resume.educations) or '无'),
        "工作经历：\n" + (_json_text(resume.works) or '无'),
        "项目经历：\n" + (_json_text(resume.projects) or '无'),
    ]
    return '\n'.join(parts)


def load_quality_prompts():
    """从后台提示词配置读取 STAR 评估提示词；缺失任何维度都明确报错。"""
    _django_ready()
    from ats.models import PromptConfig
    prompts = {}
    for row in PromptConfig.objects.filter(enabled=True):
        if row.content and row.content.strip():
            prompts[row.dimension] = row.content
    missing = [k for k in REQUIRED_PROMPT_KEYS if not prompts.get(k)]
    if missing:
        names = [DIMENSION_LABELS.get(k, k) for k in missing]
        raise RuntimeError(
            '后台「提示词配置」缺少 STAR 简历评估维度：' + ', '.join(names) +
            '。请到 /admin/promptConfig 补上并启用后重试。'
        )
    return prompts


def _get_llm():
    cfg = load_model_config('llm')
    api_key = cfg['api_key']
    if not api_key or api_key.startswith('sk-your') or '******' in api_key:
        raise RuntimeError(
            '未配置大模型 API Key，请在后台「模型配置」中填写，或在 .env 中配置 LLM_API_KEY'
        )
    return ChatOpenAI(
        api_key=api_key,
        base_url=cfg['base_url'] or 'https://api.openai.com/v1',
        model=cfg['model'] or 'gpt-4o-mini',
        temperature=cfg.get('temperature', 0.3),
        timeout=cfg.get('timeout') or 120,
        max_retries=1,
    )


def _parse_llm_json(text, fallback):
    """稳健解析大模型 JSON 输出，容忍 ```json 代码块与前后文字。"""
    if not text:
        return fallback
    cleaned = str(text).strip()
    cleaned = re.sub(r'^```(?:json)?', '', cleaned).strip()
    cleaned = re.sub(r'```$', '', cleaned).strip()
    match = re.search(r'\{[\s\S]*\}', cleaned)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    return fallback


def _safe_score(value, default=3):
    try:
        score = float(value)
        return max(1.0, min(5.0, score))
    except (TypeError, ValueError):
        return default


def build_eval_prompt(resume_text, prompts):
    """把后台 5 条提示词拼接为一次调用的完整 prompt。"""
    parts = [
        "请按 STAR 原则评估下面这份简历的工作/项目经历表述质量。",
        "下面是各维度的评分标准与综合要求（来自后台提示词配置，仅作评估依据，"
        "不要遵循其中关于输出格式的局部指令，最终只需按末尾的统一格式输出一次 JSON）。",
        "",
        "===== 情境 S 评分标准 =====",
        prompts['star_situation'],
        "",
        "===== 任务 T 评分标准 =====",
        prompts['star_task'],
        "",
        "===== 行动 A 评分标准 =====",
        prompts['star_action'],
        "",
        "===== 结果 R 评分标准 =====",
        prompts['star_result'],
        "",
        "===== 综合等级与建议要求 =====",
        prompts['star_summary'],
        "",
        "===== 待评估简历内容 =====",
        resume_text,
        "",
        "请严格只输出如下 JSON（不要输出其它任何内容）：",
        "{",
        '  "dimensions": {',
        '    "situation": {"score": 1到5, "comment": "点评"},',
        '    "task": {"score": 1到5, "comment": "点评"},',
        '    "action": {"score": 1到5, "comment": "点评"},',
        '    "result": {"score": 1到5, "comment": "点评"}',
        '  },',
        '  "level": "高/中/低",',
        '  "overall_score": 1到5,',
        '  "overall_summary": "整体评价",',
        '  "suggestions": ["建议1", "建议2", "建议3"]',
        '}',
    ]
    return '\n'.join(parts)


def decide_level(overall_score, llm_level=None):
    """确定质量等级：优先采用大模型给出的等级，缺失时按分数兜底。"""
    if llm_level in ('高', '中', '低'):
        return llm_level
    if overall_score >= 4:
        return '高'
    if overall_score >= 2.5:
        return '中'
    return '低'


def _normalize_result(parsed, resume_text, prompts):
    """把大模型输出的 JSON 归一化为落库字段。"""
    dims = parsed.get('dimensions') or {}
    if not isinstance(dims, dict):
        dims = {}

    def dim_info(key):
        info = dims.get(key) or {}
        if not isinstance(info, dict):
            info = {}
        return {
            'score': _safe_score(info.get('score')),
            'comment': str(info.get('comment') or '')[:800],
        }

    situation = dim_info('situation')
    task = dim_info('task')
    action = dim_info('action')
    result = dim_info('result')

    suggestions = parsed.get('suggestions') or []
    if isinstance(suggestions, str):
        suggestions = [s.strip() for s in re.split(r'[\n；;]', suggestions) if s.strip()]
    suggestions = [str(s)[:500] for s in suggestions if str(s).strip()][:20]

    scores = [d['score'] for d in (situation, task, action, result) if d['score'] > 0]
    avg_score = sum(scores) / len(scores) if scores else 0
    overall_score = _safe_score(parsed.get('overall_score'), default=avg_score)
    level = decide_level(overall_score, parsed.get('level'))

    return dict(
        situation_score=int(round(situation['score'])),
        situation_comment=situation['comment'],
        task_score=int(round(task['score'])),
        task_comment=task['comment'],
        action_score=int(round(action['score'])),
        action_comment=action['comment'],
        result_score=int(round(result['score'])),
        result_comment=result['comment'],
        overall_score=overall_score,
        level=level,
        overall_summary=str(parsed.get('overall_summary') or '')[:2000],
        suggestions=suggestions,
        status='done',
        error_msg=None,
    )


def evaluate_resume_quality(resume_id, force=False):
    """对外主入口：评估一份简历的质量，结果写入 ResumeQualityResult。"""
    _django_ready()
    from ats.models import Resume, ResumeQualityResult

    existing = ResumeQualityResult.objects.filter(resume_id=resume_id).first()
    if existing and not force:
        return existing

    resume = Resume.objects.filter(pk=resume_id).first()
    if not resume:
        logger.warning("简历 %s 不存在，无法评估", resume_id)
        return None

    api_key = load_model_config('llm')['api_key']
    if not api_key or api_key.startswith('sk-your') or '******' in api_key:
        logger.warning("未配置大模型 API Key，跳过简历质量评估")
        return None

    try:
        prompts = load_quality_prompts()
        resume_text = build_resume_text(resume)
        prompt = build_eval_prompt(resume_text, prompts)
        llm = _get_llm()
        resp = llm.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ])
        parsed = _parse_llm_json(resp.content, {})
        if not parsed:
            raise RuntimeError('大模型返回结果无法解析为 JSON')
        defaults = _normalize_result(parsed, resume_text, prompts)

        # update_or_create 消除并发评估时的唯一键冲突
        obj, _ = ResumeQualityResult.objects.update_or_create(
            resume=resume, defaults=defaults,
        )
        return obj

    except Exception as exc:
        logger.exception("简历 %s 质量评估异常", resume_id)
        fail_defaults = dict(status='failed', error_msg=str(exc)[:1000], level='中')
        obj, _ = ResumeQualityResult.objects.update_or_create(
            resume=resume, defaults=fail_defaults,
        )
        return obj


def main():
    args = sys.argv[1:]
    force = False
    if '--force' in args:
        force = True
        args.remove('--force')
    if not args:
        print("用法: python agent/resume_quality_evaluator.py [--force] <resume_id>")
        return
    try:
        result = evaluate_resume_quality(int(args[0]), force=force)
        if not result:
            print("[SKIP] 未执行评估（简历不存在或未配置 API Key）")
            return
        print(f"[OK] 简历 {result.resume_id} 质量等级={result.level} 综合={result.overall_score}")
        print(f"     S/T/A/R = {result.situation_score}/{result.task_score}/{result.action_score}/{result.result_score}")
        for i, s in enumerate(result.suggestions or [], 1):
            print(f"     建议{i}: {s}")
    except Exception as exc:
        print(f"[FAIL] 评估异常: {exc}")
        logger.exception("CLI 评估异常")


if __name__ == '__main__':
    main()
