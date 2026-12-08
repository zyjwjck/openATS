"""AI 引擎日志落盘配置。

用法：在 agent/__init__.py 导入本模块即可。所有 ``agent.*`` 子模块
通过 logging.getLogger 创建的 logger 会把日志同时写入 agent/log/agent.log。
"""
import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / 'log'
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / 'agent.log'

_formatter = logging.Formatter(
    '[%(asctime)s] %(levelname)s %(name)s: %(message)s'
)


def install_file_handler():
    """为 agent 命名空间挂载文件处理器，重复调用不会叠加 handler。"""
    agent_logger = logging.getLogger('agent')
    agent_logger.setLevel(logging.INFO)
    agent_logger.propagate = True
    for handler in agent_logger.handlers:
        if getattr(handler, '_agent_file_handler', False):
            return agent_logger
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setFormatter(_formatter)
    file_handler._agent_file_handler = True
    agent_logger.addHandler(file_handler)
    return agent_logger


install_file_handler()
