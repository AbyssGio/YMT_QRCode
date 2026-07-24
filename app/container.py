"""依赖装配 (composition root)。

集中把抽象接口与具体实现绑定在一处: 视图层通过本模块获取业务
Service 与 Storage, 而不直接依赖具体的 Repository / Storage 实现。
将来更换实现 (如换对象存储、换 ORM) 只需改这里, 视图零改动。
"""
from flask import current_app, g

from app.repositories.fish_repository import SqlAlchemyFishRepository
from app.services.fish_service import FishService
from app.storage.base import AbstractStorage


def get_storage() -> AbstractStorage:
    """返回当前应用的文件存储实现 (由应用工厂创建并挂载)。"""
    return current_app.extensions["storage"]


def get_fish_service() -> FishService:
    """构建鱼类业务 Service, 请求内复用。

    Service 依赖的具体 Repository 实现在此绑定; 使用 flask.g 缓存,
    保证同一请求内只装配一次。
    """
    if "fish_service" not in g:
        g.fish_service = FishService(SqlAlchemyFishRepository())
    return g.fish_service
