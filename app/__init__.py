"""应用工厂。

通过 create_app 构建 Flask 实例, 使应用与运行环境解耦: 本地开发、
Vercel Serverless、自建云服务器均调用同一入口。
"""
import os

from flask import Flask

from .config import get_config
from .extensions import db, migrate

# Vercel 等 Serverless 平台部署文件系统只读, 仅 /tmp 可写
IS_SERVERLESS = bool(os.environ.get("VERCEL"))


def create_app(config=None) -> Flask:
    """创建并配置 Flask 应用实例。

    :param config: 可选的配置对象, 便于测试时注入。默认按 FLASK_ENV 选择。
    """
    # Serverless 环境下项目目录只读, instance 目录改到可写的 /tmp
    instance_path = "/tmp/instance" if IS_SERVERLESS else None
    app = Flask(__name__, instance_relative_config=True, instance_path=instance_path)
    app.config.from_object(config or get_config())

    # 确保 instance 目录存在 (本地 SQLite / 临时文件)
    os.makedirs(app.instance_path, exist_ok=True)

    _init_extensions(app)
    _register_blueprints(app)
    _register_context(app)

    return app


def _init_extensions(app: Flask) -> None:
    """绑定扩展到应用。"""
    db.init_app(app)
    migrate.init_app(app, db)

    # 导入模型以便 Alembic 迁移能发现表定义
    from . import models  # noqa: F401

    _init_storage(app)


def _init_storage(app: Flask) -> None:
    """创建并挂载文件存储实例。

    本地开发用 LocalStorage (static/uploads); 生产环境可在此处
    换成对象存储实现 (路线图阶段 5), 上层无感知。
    """
    from .storage.local_storage import LocalStorage

    # Serverless 环境项目目录只读, 上传目录改到可写的 /tmp (临时, 冷启动后丢失;
    # 生产持久化由路线图阶段 5 的对象存储实现替换)
    if IS_SERVERLESS:
        upload_dir = "/tmp/uploads"
    else:
        upload_dir = os.path.join(app.static_folder, "uploads")
    app.extensions["storage"] = LocalStorage(base_dir=upload_dir)


def _register_blueprints(app: Flask) -> None:
    """注册蓝图。"""
    from .blueprints.admin import admin_bp
    from .blueprints.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")


def _register_context(app: Flask) -> None:
    """注入模板全局变量: 品牌 logo 与品牌名, 供所有页面 (导航栏) 使用。"""
    from . import options
    from .branding import logo_url

    @app.context_processor
    def inject_brand():
        return {"brand_logo": logo_url(), "brand_name": options.brand_name()}
