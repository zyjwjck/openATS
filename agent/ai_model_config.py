"""
AI 模型配置领域服务（归属 agent 模块）

职责：
  - ModelConfig 多条配置的读取与保存（支持 llm/ocr/text2image/embedding/rerank）
  - API Key 脱敏
  - 给各分析场景用的配置解析：按 model_type 取默认/启用的配置，数据库无配置回退 .env

Django 的 views.admin.model_config 仅做 HTTP 适配，调用本模块，不含业务逻辑。
"""
import os
import sys
import logging
from pathlib import Path

logger = logging.getLogger("agent.ai_model_config")

# ---- 让本模块既能被 Django 视图调用，也能被独立脚本 import ----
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


def _django_ready():
    import django
    from django.apps import apps as django_apps
    if not django_apps.ready:
        django.setup()


def mask_key(key):
    """API Key 脱敏显示：仅保留前6后4位"""
    if not key:
        return ''
    if len(key) <= 10:
        return '******'
    return key[:6] + '******' + key[-4:]


def get_configs_view_data(model_type=None):
    """给后台页面展示的配置列表（API Key 脱敏 + 是否已配置标记）"""
    _django_ready()
    from ats.models import ModelConfig
    from ats.serializers import ModelConfigSerializer
    qs = ModelConfig.objects.all()
    if model_type:
        qs = qs.filter(model_type=model_type)
    data = ModelConfigSerializer(qs, many=True).data
    for item in data:
        raw = item.get('api_key') or ''
        item['api_key_configured'] = bool(raw)
        item['api_key'] = mask_key(raw)
    return data


def save_config(data, pk=None):
    """
    新增或更新配置。返回 (success: bool, payload)。
    data 为字段字典；api_key 留空/脱敏串时表示保留原 Key（更新场景）。
    """
    _django_ready()
    from ats.models import ModelConfig
    from ats.serializers import ModelConfigSerializer
    data = dict(data)

    obj = None
    if pk:
        obj = ModelConfig.objects.filter(pk=pk).first()
    raw_key = data.get('api_key')
    if obj and (raw_key is None or raw_key == '' or '******' in str(raw_key)):
        data.pop('api_key', None)

    # 设为默认时，同类型其他配置取消默认
    if data.get('is_default') in (True, 'true', 'True', '1', 1):
        mtype = data.get('model_type') or (obj.model_type if obj else 'llm')
        others = ModelConfig.objects.filter(model_type=mtype, is_default=True)
        if obj:
            others = others.exclude(pk=obj.pk)
        others.update(is_default=False)

    serializer = ModelConfigSerializer(obj, data=data, partial=bool(obj))
    if serializer.is_valid():
        serializer.save()
        return True, mask_key(serializer.data.get('api_key') or '')
    return False, serializer.errors


def delete_config(pk):
    _django_ready()
    from ats.models import ModelConfig
    deleted, _ = ModelConfig.objects.filter(pk=pk).delete()
    return deleted > 0


def load_config(model_type='llm'):
    """
    给各 AI 场景用：按类型取配置（优先 default，其次首个 enabled）。
    数据库无该类型配置时，llm 类型回退 .env 环境变量，其他类型返回空壳配置。
    """
    cfg = {'api_key': '', 'base_url': '', 'model': '', 'timeout': 120, 'temperature': 0.3,
           'supports_vision': False, 'provider': '', 'model_type': model_type}
    try:
        _django_ready()
        from ats.models import ModelConfig
        row = ModelConfig.objects.filter(model_type=model_type, enabled=True).order_by('-is_default', 'id').first()
        if row:
            return {
                'api_key': row.api_key or '',
                'base_url': row.base_url or '',
                'model': row.model or '',
                'timeout': row.timeout or 120,
                'temperature': row.temperature if row.temperature is not None else 0.3,
                'supports_vision': bool(row.supports_vision),
                'provider': row.provider or '',
                'model_type': row.model_type,
            }
    except Exception as e:
        logger.warning(f"读取数据库模型配置失败，回退环境变量: {e}")

    # 仅 llm 回退 .env（兼容旧配置方式）
    if model_type == 'llm':
        cfg.update({
            'api_key': os.getenv('LLM_API_KEY', ''),
            'base_url': os.getenv('LLM_BASE_URL', 'https://api.openai.com/v1'),
            'model': os.getenv('LLM_MODEL', 'gpt-4o-mini'),
            'timeout': int(os.getenv('LLM_TIMEOUT', '120')),
        })
    return cfg
