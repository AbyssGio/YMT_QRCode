"""鱼类商品溯源数据模型。"""
import uuid
from datetime import datetime, date

from app.extensions import db


def _gen_uuid() -> str:
    """生成字符串形式的 UUID 主键。

    使用字符串而非数据库原生 UUID 类型, 以便同一模型在本地 SQLite
    与生产 Postgres 上都能无差别运行。
    """
    return str(uuid.uuid4())


class FishProduct(db.Model):
    """一条鱼类商品溯源记录。"""

    __tablename__ = "fish_products"

    # 不可猜测的主键, 直接用于二维码指向的公开溯源 URL
    id = db.Column(db.String(36), primary_key=True, default=_gen_uuid)

    product_name = db.Column(db.String(120), nullable=False)  # 品名
    species = db.Column(db.String(120), nullable=True)         # 鱼种
    batch_no = db.Column(db.String(80), unique=True, nullable=False, index=True)  # 批次号

    origin = db.Column(db.String(200), nullable=True)   # 产地 (省份)
    farm = db.Column(db.String(200), nullable=True)     # 基地地址
    growth_cycle = db.Column(db.String(40), nullable=True)   # 鱼种生长周期

    farming_method = db.Column(db.String(40), nullable=True)  # 养殖方式 (生态/吊水/传统)

    # 质检图片文件名 (从预置图库 app/static/inspection/ 中选择)
    inspection_image = db.Column(db.String(200), nullable=True)

    # 图片路径列表, 由 Storage 抽象层管理具体存储位置
    images = db.Column(db.JSON, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    def to_dict(self) -> dict:
        """序列化为可直接 JSON 输出的字典。"""

        def _iso(value):
            if isinstance(value, (datetime, date)):
                return value.isoformat()
            return value

        return {
            "id": self.id,
            "product_name": self.product_name,
            "species": self.species,
            "batch_no": self.batch_no,
            "origin": self.origin,
            "farm": self.farm,
            "growth_cycle": self.growth_cycle,
            "farming_method": self.farming_method,
            "inspection_image": self.inspection_image,
            "images": self.images or [],
            "created_at": _iso(self.created_at),
            "updated_at": _iso(self.updated_at),
        }

    def __repr__(self) -> str:
        return f"<FishProduct {self.batch_no} {self.product_name}>"
