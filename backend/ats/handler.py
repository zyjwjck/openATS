"""统一接口响应工具。

``APIResponse`` 保持业务码、提示信息和可选数据的固定结构；
``ok`` / ``fail`` 两个类方法用于快速构造常见结果。
"""
from typing import Any, Dict, Mapping, Optional

from rest_framework.response import Response

SUCCESS_CODE = 0
FAILURE_CODE = 1


class EnvelopeComposer:
    """负责组装业务响应体，不感知 HTTP 传输细节。"""

    @staticmethod
    def compose(
        business_code: int,
        message: str,
        payload: Optional[Any],
        extra_fields: Mapping[str, Any],
    ) -> Dict[str, Any]:
        envelope: Dict[str, Any] = {'code': business_code, 'msg': message}
        if payload is not None:
            envelope['data'] = payload
        for field_name, field_value in extra_fields.items():
            envelope[field_name] = field_value
        return envelope


class TransportComposer:
    """负责组装传给 DRF Response 的传输参数。"""

    @staticmethod
    def compose(
        http_status: int,
        response_headers: Optional[Mapping[str, str]],
        media_type: Optional[str],
    ) -> Dict[str, Any]:
        return {
            'status': http_status,
            'template_name': None,
            'headers': response_headers,
            'exception': False,
            'content_type': media_type,
        }


class APIResponse(Response):
    """带业务码的 DRF 响应对象。"""

    def __init__(self, code=0, msg='', data=None, status=200,
                 headers=None, content_type=None, **kwargs):
        envelope = EnvelopeComposer.compose(code, msg, data, kwargs)
        transport = TransportComposer.compose(status, headers, content_type)
        super().__init__(data=envelope, **transport)

    @classmethod
    def create(cls, business_code: int, message: str, payload: Optional[Any],
               http_status: int, extra_fields: Mapping[str, Any]):
        return cls(code=business_code, msg=message, data=payload,
                   status=http_status, **extra_fields)

    @classmethod
    def ok(cls, data=None, msg='操作成功', status=200, **kwargs):
        return cls.create(SUCCESS_CODE, msg, data, status, kwargs)

    @classmethod
    def fail(cls, msg='操作失败', code=1, status=200, **kwargs):
        return cls.create(code, msg, None, status, kwargs)