"""AI 模型配置 HTTP 适配层；业务逻辑在 agent/ai_model_config.py。"""
from rest_framework.decorators import api_view

from ats.handler import APIResponse
from agent.ai_model_config import get_configs_view_data, save_config as do_save_config, delete_config


@api_view(['GET'])
def list_api(request):
    model_type = request.GET.get('model_type')
    return APIResponse(code=0, msg='查询成功', data=get_configs_view_data(model_type))


@api_view(['POST'])
def create(request):
    data = request.data.dict() if hasattr(request.data, 'dict') else dict(request.data)
    success, payload = do_save_config(data)
    if success:
        return APIResponse(code=0, msg='创建成功')
    return APIResponse(code=1, msg='创建失败', data=payload)


@api_view(['POST'])
def update(request):
    pk = request.GET.get('id')
    data = request.data.dict() if hasattr(request.data, 'dict') else dict(request.data)
    success, payload = do_save_config(data, pk=pk)
    if success:
        return APIResponse(code=0, msg='更新成功')
    return APIResponse(code=1, msg='更新失败', data=payload)


@api_view(['POST'])
def delete(request):
    pk = request.GET.get('id')
    if not pk or not delete_config(pk):
        return APIResponse(code=1, msg='删除失败')
    return APIResponse(code=0, msg='删除成功')
