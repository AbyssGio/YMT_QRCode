"""文件存储层 (Storage)。"""
from .base import AbstractStorage
from .local_storage import LocalStorage

__all__ = ["AbstractStorage", "LocalStorage"]
