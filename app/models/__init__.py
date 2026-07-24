"""ORM 模型包。

集中导出模型, 便于应用工厂一次性导入以供 Alembic 发现表定义。
"""
from .fish import FishProduct

__all__ = ["FishProduct"]
