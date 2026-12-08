"""摘要计算与数据转换工具。"""

import hashlib


def md5value(key):
    """计算字符串的 MD5 摘要（小写十六进制）"""
    digest = hashlib.md5()
    digest.update(str(key).encode('utf-8'))
    hashed = digest.hexdigest().lower()
    print('计算md5:', hashed)
    return hashed


def dict_fetchall(cursor):
    """把游标查询结果集转换成字典列表"""
    field_names = [field[0] for field in cursor.description]
    return [dict(zip(field_names, row)) for row in cursor.fetchall()]
