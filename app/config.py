"""应用配置。

全部配置项均来自环境变量 (统一经由 env.Env 读取), 代码中不含硬编码
密钥, 便于在 Vercel 与自建云服务器之间迁移: 换环境只需换环境变量,
不改代码。
"""
from .env import Env


def _normalize_db_url(url: str) -> str:
    """规范化数据库连接串。

    某些托管服务 (如 Neon/Heroku) 提供的连接串以 ``postgres://`` 开头,
    SQLAlchemy 需要 ``postgresql+psycopg2://`` 方言前缀。
    """
    if not url:
        return url
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url


class Config:
    """基础配置, 各环境共用。"""

    SECRET_KEY = Env.SECRET_KEY.get()
    ADMIN_PASSWORD = Env.ADMIN_PASSWORD.get()

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # 连接预检, 避免 Serverless 环境下的陈旧连接报错
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}


class DevConfig(Config):
    """本地开发配置。

    未配置 DATABASE_URL 时回退到 instance/ 下的本地 SQLite, 保证无
    Postgres 时也能直接启动。
    """

    DEBUG = True

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:  # noqa: N802 (Flask 约定大写)
        url = _normalize_db_url(Env.DATABASE_URL.get())
        return url or "sqlite:///dev.db"


class ProdConfig(Config):
    """生产配置, 强制使用外部 Postgres。"""

    DEBUG = False

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:  # noqa: N802
        url = _normalize_db_url(Env.DATABASE_URL.get())
        if not url:
            raise RuntimeError("生产环境必须设置 DATABASE_URL 环境变量")
        return url


# 环境名到配置类的映射
CONFIG_MAP = {
    "development": DevConfig,
    "production": ProdConfig,
}


def get_config():
    """根据 FLASK_ENV 选择配置类实例。"""
    env = Env.FLASK_ENV.get()
    config_cls = CONFIG_MAP.get(env, DevConfig)
    return config_cls()
