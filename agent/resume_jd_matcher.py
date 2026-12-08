"""
简历-岗位匹配分析（LangGraph 并行版）

分析对象：求职者投递的简历(Resume) 与 岗位招聘信息(Jd) 的匹配度。
流程：
  1. 读取投递记录 submit_id 对应的 Jd / Resume 文本
  2. 从后台「提示词」配置（PromptConfig 表）读取 4 维度 + 汇总提示词；未配置则明确报错
  3. LangGraph 并行调用大模型 4 次（匹配度 / 优势 / 劣势 / 风险点），各输出 1-5 分 + 摘要
  4. 汇总节点再调用大模型 1 次，产出整体分析文字与综合评分
  5. 结果写入 MatchResult；相同 submit 已分析过则跳过（幂等）

用法：
    python agent/resume_jd_matcher.py <submit_id>            # 分析单条投递
    python agent/resume_jd_matcher.py --force <submit_id>    # 强制重新分析
也可以被 Django 直接调用：from agent.resume_jd_matcher import analyze_resume_jd_match
"""
import os
import sys
import json
import re
import logging
from pathlib import Path

logger = logging.getLogger("agent.resume_jd_matcher")

# ---- 让脚本既能独立运行又能被 Django import ----
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SERVER_DIR = PROJECT_ROOT / 'backend'
for p in (str(SERVER_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

# 加载 .env（python-dotenv）
try:
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / '.env')
except Exception:
    pass

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# ---- LangGraph / LangChain ----
from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from agent.ai_model_config import load_config as load_model_config


# 维度标识与展示名（与后台「提示词」配置的 dimension 一致）
DIMENSION_KEYS = ['match', 'strength', 'weakness', 'risk']
REQUIRED_PROMPT_KEYS = DIMENSION_KEYS + ['summary']
DIMENSION_LABELS = {
    'match': '匹配度', 'strength': '优势', 'weakness': '劣势', 'risk': '风险点',
}


# ============================================================
# 数据准备
# ============================================================
def _django_ready():
    import django
    from django.apps import apps as django_apps
    if not django_apps.ready:
        django.setup()


def _json_text(value):
    """把 JSON 字段（教育/工作/项目经历）转成可读文本"""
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


def build_jd_text(jd):
    parts = [
        f"岗位名称：{jd.title or ''}",
        f"岗位类型：{jd.jd_type or ''}",
        f"薪资范围：{jd.salary_min or ''}k - {jd.salary_max or ''}k（{jd.salary or ''}）",
        f"工作地点：{jd.location or ''}",
        f"学历要求：{jd.education or ''}",
        f"年龄要求：{jd.age or ''}",
        f"经验要求：{jd.work_expe or ''}",
        f"技能要求：{', '.join(jd.skills or []) if jd.skills else '无'}",
        f"岗位职责：{jd.responsibilities or '无'}",
        f"任职要求：{jd.requirements or '无'}",
    ]
    return '\n'.join(parts)


def build_resume_text(resume):
    if not resume:
        return '（该投递未关联简历）'
    edu_labels = []
    try:
        edu_labels = [t.title for t in resume.labels.all()]
    except Exception:
        pass
    parts = [
        f"姓名：{resume.name or ''}",
        f"性别：{resume.sex or ''}",
        f"学历：{resume.education or ''}",
        f"毕业院校：{resume.school or ''}",
        f"期望岗位：{resume.expect_jd or ''}",
        f"期望城市：{resume.intention_city or ''}",
        f"期望薪酬：{resume.expect_salary or ''}",
        f"技能标签：{', '.join(edu_labels) if edu_labels else '无'}",
        "教育经历：\n" + (_json_text(resume.educations) or '无'),
        "工作经历：\n" + (_json_text(resume.works) or '无'),
        "项目经历：\n" + (_json_text(resume.projects) or '无'),
    ]
    return '\n'.join(parts)


def load_resume_jd_prompts():
    """
    从后台「提示词」配置（PromptConfig 表）读取全部维度提示词。
    不再在代码中写死兜底；缺失任一维度则明确报错，引导到后台配置。
    """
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
            f'后台「提示词」配置缺失维度：{", ".join(names)}。'
            '请到 /admin/promptConfig 补上并启用后重试。'
        )
    return prompts


# ============================================================
# LangGraph：4 维度并行 + 汇总
# ============================================================
class ResumeJdAnalyzeState(TypedDict):
    jd_text: str
    resume_text: str
    prompts: dict
    # 并行结果通过 operator.add 归并
    dimensions: Annotated[list, operator.add]
    overall: dict


def _get_llm():
    cfg = load_model_config('llm')
    api_key = cfg['api_key']
    if not api_key or api_key.startswith('sk-your') or '******' in api_key:
        raise RuntimeError('未配置大模型 API Key，请在后台「大模型配置」中填写，或在 .env 中配置 LLM_API_KEY')
    return ChatOpenAI(
        api_key=api_key,
        base_url=cfg['base_url'] or 'https://api.openai.com/v1',
        model=cfg['model'] or 'gpt-4o-mini',
        temperature=cfg.get('temperature', 0.3),
        timeout=cfg['timeout'],
        max_retries=1,
    )


def _parse_llm_json(text, fallback_score=3):
    """从大模型输出中稳健解析 JSON（容忍 ```json 包裹和前后文字）"""
    if not text:
        return {'score': fallback_score, 'summary': '无分析结果'}
    cleaned = text.strip()
    cleaned = re.sub(r'^```(?:json)?', '', cleaned).strip()
    cleaned = re.sub(r'```$', '', cleaned).strip()
    m = re.search(r'\{[\s\S]*\}', cleaned)
    if m:
        try:
            data = json.loads(m.group(0))
            score = data.get('score', fallback_score)
            try:
                score = float(score)
            except (TypeError, ValueError):
                score = fallback_score
            return {'score': score, 'summary': str(data.get('summary', ''))[:500]}
        except Exception:
            pass
    sm = re.search(r'(\d(?:\.\d)?)', cleaned)
    score = float(sm.group(1)) if sm else fallback_score
    return {'score': score, 'summary': cleaned[:500]}


def _dimension_node(dim):
    """生成某个维度的分析节点"""

    def node(state: ResumeJdAnalyzeState):
        prompt_tpl = state['prompts'][dim]  # 必来自后台配置，代码内无兜底
        prompt = prompt_tpl.replace('{jd_text}', state['jd_text']).replace('{resume_text}', state['resume_text'])
        logger.info(f"调用大模型分析维度: {dim}")
        try:
            resp = _get_llm().invoke([
                SystemMessage(content="你是严谨的招聘分析助手，只输出 JSON，不要输出多余文字。"),
                HumanMessage(content=prompt),
            ])
            parsed = _parse_llm_json(resp.content)
        except Exception as e:
            logger.exception(f"维度 {dim} 分析失败")
            parsed = {'score': 0, 'summary': f'分析失败：{e}', 'error': str(e)}
        return {'dimensions': [{'dimension': dim, **parsed}]}

    return node


def _summary_node(state: ResumeJdAnalyzeState):
    """汇总节点：4 维度完成后调用大模型产出整体分析"""
    dims = state['dimensions']
    dim_text_lines = []
    valid_scores = []
    for d in dims:
        label = DIMENSION_LABELS.get(d['dimension'], d['dimension'])
        dim_text_lines.append(f"{label}：{d.get('score', 0)}分 —— {d.get('summary', '')}")
        if d.get('score', 0) > 0:
            valid_scores.append(float(d['score']))
    dimensions_text = '\n'.join(dim_text_lines) or '无'

    overall_score = round(sum(valid_scores) / len(valid_scores), 2) if valid_scores else 0

    prompt_tpl = state['prompts']['summary']  # 必来自后台配置
    prompt = (prompt_tpl
              .replace('{jd_text}', state['jd_text'])
              .replace('{resume_text}', state['resume_text'])
              .replace('{dimensions_text}', dimensions_text))
    try:
        resp = _get_llm().invoke([
            SystemMessage(content="你是严谨的招聘分析助手，只输出 JSON，不要输出多余文字。"),
            HumanMessage(content=prompt),
        ])
        parsed = _parse_llm_json(resp.content, fallback_score=overall_score)
        overall_summary = parsed['summary']
        if parsed.get('score', 0) > 0:
            overall_score = parsed['score']
    except Exception as e:
        logger.exception("汇总分析失败")
        overall_summary = f'汇总分析失败：{e}'

    return {'overall': {'score': overall_score, 'summary': overall_summary}}


def build_resume_jd_match_graph():
    builder = StateGraph(ResumeJdAnalyzeState)
    for dim in DIMENSION_KEYS:
        builder.add_node(dim, _dimension_node(dim))
    builder.add_node('summary', _summary_node)

    for dim in DIMENSION_KEYS:
        builder.add_edge(START, dim)
        builder.add_edge(dim, 'summary')
    builder.add_edge('summary', END)
    return builder.compile()


def _notify_high_match(submit, overall_score):
    """按 HR 订阅偏好生成高匹配通知，失败不影响匹配结果落库。"""
    try:
        from ats.notification_service import notify_high_match
        notify_high_match(submit, overall_score)
    except Exception as exc:
        logger.exception("生成高匹配通知失败(submit=%s): %s", getattr(submit, 'pk', None), exc)


# ============================================================
# 对外 API
# ============================================================
def analyze_resume_jd_match(submit_id, force=False):
    """分析指定投递的简历-岗位匹配；已分析过（未强制）直接跳过。返回 MatchResult 或 None"""
    _django_ready()
    from ats.models import Submit, MatchResult

    existing = MatchResult.objects.filter(submit_id=submit_id).first()
    if existing and not force:
        logger.info(f"投递 {submit_id} 已分析过，跳过")
        return existing

    submit = Submit.objects.select_related('jd', 'resume').filter(pk=submit_id).first()
    if not submit or not submit.jd:
        logger.warning(f"投递 {submit_id} 不存在或缺少岗位，跳过分析")
        return None

    api_key = load_model_config('llm')['api_key']
    if not api_key or api_key.startswith('sk-your') or '******' in api_key:
        logger.warning('未配置大模型 API Key，跳过简历-岗位匹配分析（请在后台「大模型配置」中配置）')
        return None

    jd_text = build_jd_text(submit.jd)
    resume_text = build_resume_text(submit.resume)
    prompts = load_resume_jd_prompts()  # 缺失会抛错，由调用方记录

    graph = build_resume_jd_match_graph()
    result = graph.invoke({
        'jd_text': jd_text,
        'resume_text': resume_text,
        'prompts': prompts,
        'dimensions': [],
        'overall': {},
    })

    dim_map = {d['dimension']: d for d in result.get('dimensions', [])}
    overall = result.get('overall', {})

    errors = [d.get('summary', '') for d in dim_map.values() if str(d.get('summary', '')).startswith('分析失败')]
    status = 'failed' if (errors or not overall.get('summary')) else 'done'

    defaults = dict(
        submit=submit,
        match_score=_int_score(dim_map.get('match')),
        match_summary=dim_map.get('match', {}).get('summary', ''),
        strength_score=_int_score(dim_map.get('strength')),
        strength_summary=dim_map.get('strength', {}).get('summary', ''),
        weakness_score=_int_score(dim_map.get('weakness')),
        weakness_summary=dim_map.get('weakness', {}).get('summary', ''),
        risk_score=_int_score(dim_map.get('risk')),
        risk_summary=dim_map.get('risk', {}).get('summary', ''),
        overall_score=float(overall.get('score', 0) or 0),
        overall_summary=overall.get('summary', '') or '',
        status=status,
        error_msg='；'.join(errors)[:1000] if errors else None,
    )

    if existing and force:
        for k, v in defaults.items():
            if k != 'submit':
                setattr(existing, k, v)
        existing.save()
        _notify_high_match(submit, defaults.get('overall_score'))
        return existing

    result = MatchResult.objects.create(**defaults)
    _notify_high_match(submit, defaults.get('overall_score'))
    return result


def _int_score(dim_result):
    if not dim_result:
        return 0
    s = dim_result.get('score', 0)
    try:
        return int(round(float(s)))
    except (TypeError, ValueError):
        return 0


def main():
    args = sys.argv[1:]
    if not args:
        print('用法: python agent/resume_jd_matcher.py [--force] <submit_id>')
        sys.exit(1)
    force = '--force' in args
    submit_ids = [a for a in args if a != '--force']
    for pid in submit_ids:
        try:
            result = analyze_resume_jd_match(int(pid), force=force)
            if result:
                print(f"[OK] 投递 {pid} 简历-岗位匹配分析完成 status={result.status} 综合评分={result.overall_score}")
                print(f"     整体分析：{result.overall_summary}")
            else:
                print(f"[SKIP] 投递 {pid} 无需分析")
        except Exception as e:
            print(f"[FAIL] 投递 {pid} 分析异常：{e}")
            logger.exception(f"分析投递 {pid} 异常")


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')
    main()
