"""Repository 抽象接口。

定义数据访问契约, 业务层只依赖此接口。更换持久化实现 (如从
SQLAlchemy 换到其他 ORM 或外部 API) 时, 只需新增一个实现类,
业务代码零改动。
"""
from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class AbstractRepository(ABC, Generic[T]):
    """通用数据访问接口。"""

    @abstractmethod
    def get(self, entity_id: str) -> Optional[T]:
        """按主键获取单个实体, 不存在返回 None。"""
        raise NotImplementedError

    @abstractmethod
    def list(self) -> list[T]:
        """返回全部实体列表。"""
        raise NotImplementedError

    @abstractmethod
    def add(self, entity: T) -> T:
        """新增一个实体并返回。"""
        raise NotImplementedError

    @abstractmethod
    def update(self, entity: T) -> T:
        """更新一个已存在的实体并返回。"""
        raise NotImplementedError

    @abstractmethod
    def delete(self, entity_id: str) -> bool:
        """按主键删除实体, 成功返回 True, 不存在返回 False。"""
        raise NotImplementedError

    @abstractmethod
    def find_by_batch(self, batch_no: str) -> Optional[T]:
        """按批次号查找实体。"""
        raise NotImplementedError
