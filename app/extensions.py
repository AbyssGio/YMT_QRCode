"""Flask 扩展单例。

在此集中实例化扩展对象, 由应用工厂在 create_app 中调用 init_app 绑定,
避免循环导入, 也便于测试时替换。
"""
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

# 全局数据库对象, 模型通过 db.Model 定义
db = SQLAlchemy()

# Alembic 迁移管理
migrate = Migrate()
