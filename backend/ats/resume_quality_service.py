"""简历质量评估触发服务：用独立子进程异步执行，避免阻塞保存接口与线程事件循环问题。"""
import logging
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger("resume_quality_service")

# agent 脚本与虚拟环境 python 的绝对路径
PROJECT_ROOT = Path(__file__).resolve().parents[2]
AGENT_SCRIPT = PROJECT_ROOT / 'agent' / 'resume_quality_evaluator.py'
PYTHON_EXE = Path(sys.executable)


def trigger_resume_quality_async(resume_id, force=False):
    """启动独立 Python 进程执行 STAR 质量评估，立即返回不阻塞。"""
    cmd = [str(PYTHON_EXE), str(AGENT_SCRIPT)]
    if force:
        cmd.append('--force')
    cmd.append(str(resume_id))
    try:
        subprocess.Popen(
            cmd, cwd=str(PROJECT_ROOT),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
        )
        logger.info(f"已启动简历 {resume_id} 质量评估进程")
        return True
    except Exception as e:
        logger.exception(f"启动简历 {resume_id} 质量评估进程失败: {e}")
        return False
