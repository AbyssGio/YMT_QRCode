"""数据访问层 (Repository)。"""
from .base import AbstractRepository
from .fish_repository import SqlAlchemyFishRepository

__all__ = ["AbstractRepository", "SqlAlchemyFishRepository"]
