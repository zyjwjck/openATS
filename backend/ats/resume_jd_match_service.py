"""简历-岗位匹配分析触发服务：投递后异步触发，避免阻塞投递接口。"""
import logging
import threading

logger = logging.getLogger("resume_jd_match_service")


def trigger_resume_jd_match_async(submit_id):
    """异步触发某条投递的简历-岗位匹配分析（幂等由 agent 保证）"""
    def run():
        try:
            from agent.resume_jd_matcher import analyze_resume_jd_match
            analyze_resume_jd_match(submit_id)
        except Exception as e:
            logger.exception(f"投递 {submit_id} 简历-岗位匹配分析异常: {e}")

    t = threading.Thread(target=run, daemon=True, name=f"resume-jd-match-{submit_id}")
    t.start()
    return t
