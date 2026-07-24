"""鱼类商品业务逻辑。

Service 只依赖 AbstractRepository 抽象接口, 由外部注入具体实现,
从而与持久化技术解耦, 也便于单元测试时注入内存实现。
"""
from typing import Optional

from app.models.fish import FishProduct
from app.repositories.base import AbstractRepository


class DuplicateBatchError(Exception):
    """批次号已存在。"""


class FishService:
    """封装鱼类商品的业务操作。"""

    def __init__(self, repository: AbstractRepository[FishProduct]):
        self._repo = repository

    def get(self, product_id: str) -> Optional[FishProduct]:
        return self._repo.get(product_id)

    def get_by_batch(self, batch_no: str) -> Optional[FishProduct]:
        """按批次号查找, 供公开溯源查询使用。"""
        if not batch_no:
            return None
        return self._repo.find_by_batch(batch_no)

    def list_all(self) -> list[FishProduct]:
        return self._repo.list()

    def create(self, data: dict) -> FishProduct:
        """创建一条溯源记录。

        校验批次号唯一, 冲突时抛出 DuplicateBatchError。
        """
        batch_no = data.get("batch_no")
        if batch_no and self._repo.find_by_batch(batch_no):
            raise DuplicateBatchError(f"批次号已存在: {batch_no}")
        product = FishProduct(**data)
        return self._repo.add(product)

    def update(self, product_id: str, data: dict) -> Optional[FishProduct]:
        """更新记录, 不存在返回 None。"""
        product = self._repo.get(product_id)
        if product is None:
            return None
        new_batch = data.get("batch_no")
        if new_batch and new_batch != product.batch_no:
            existing = self._repo.find_by_batch(new_batch)
            if existing and existing.id != product_id:
                raise DuplicateBatchError(f"批次号已存在: {new_batch}")
        for key, value in data.items():
            if hasattr(product, key):
                setattr(product, key, value)
        return self._repo.update(product)

    def delete(self, product_id: str) -> bool:
        return self._repo.delete(product_id)
