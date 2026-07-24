"""基于 SQLAlchemy 的鱼类商品 Repository 实现。"""
from typing import Optional

from app.extensions import db
from app.models.fish import FishProduct

from .base import AbstractRepository


class SqlAlchemyFishRepository(AbstractRepository[FishProduct]):
    """使用 db.session 操作 FishProduct 表。

    仅负责持久化, 不提交事务的边界由业务层 (Service) 控制, 这里在写
    操作后 flush 以获得主键, 由调用方决定何时 commit。为保持接口简单,
    本实现直接 commit; 后续如需事务编排可下沉到 Unit of Work。
    """

    def get(self, entity_id: str) -> Optional[FishProduct]:
        return db.session.get(FishProduct, entity_id)

    def list(self) -> list[FishProduct]:
        stmt = db.select(FishProduct).order_by(FishProduct.created_at.desc())
        return list(db.session.scalars(stmt).all())

    def add(self, entity: FishProduct) -> FishProduct:
        db.session.add(entity)
        db.session.commit()
        return entity

    def update(self, entity: FishProduct) -> FishProduct:
        db.session.add(entity)
        db.session.commit()
        return entity

    def delete(self, entity_id: str) -> bool:
        entity = self.get(entity_id)
        if entity is None:
            return False
        db.session.delete(entity)
        db.session.commit()
        return True

    def find_by_batch(self, batch_no: str) -> Optional[FishProduct]:
        stmt = db.select(FishProduct).filter_by(batch_no=batch_no)
        return db.session.scalars(stmt).first()
