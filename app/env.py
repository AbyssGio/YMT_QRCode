"""环境变量注册表。

以 "变量清单/注册表" 的形式集中登记项目所需的全部环境变量: 每个变量的
名称、默认值、类型转换与说明都在此声明, 作为唯一的元数据来源 (single
source of truth)。

值本身仍由运行环境注入 (本地 .env / 生产平台环境变量), 本文件不含任何
真实密钥, 可安全提交到版本库, 也便于迁移时一眼看全项目依赖的变量。

新增一个环境变量, 只需在 Env 类中补充一行 EnvVar 声明即可。
"""
import os
from dataclasses import dataclass
from typing import Any, Callable, List

from dotenv import load_dotenv

# 导入本模块即完成 .env 加载 (本地开发); 生产环境由平台注入,
# load_dotenv 不会覆盖已存在的系统环境变量。
load_dotenv()


# --- 类型转换器 (将环境变量原始字符串转成目标类型) ---

def as_str(raw: str) -> str:
    """原样返回字符串。"""
    return raw


def as_lower(raw: str) -> str:
    """去空白并转小写 (用于枚举型取值, 如运行环境名)。"""
    return raw.strip().lower()


def as_bool(raw: str) -> bool:
    """解析布尔值, 支持 1/true/yes/on (不区分大小写)。"""
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class EnvVar:
    """单个环境变量的定义 (元数据 + 读取逻辑)。

    :param key: 环境变量名
    :param default: 未设置时的默认值
    :param description: 用途说明, 供查阅与生成文档
    :param cast: 原始字符串到目标类型的转换器
    :param required: 是否为生产环境必需 (缺失时由调用方决定如何处理)
    """

    key: str
    default: Any = ""
    description: str = ""
    cast: Callable[[str], Any] = as_str
    required: bool = False

    def get(self) -> Any:
        """读取当前值: 环境中存在则转换返回, 否则返回默认值。"""
        raw = os.environ.get(self.key)
        if raw is None:
            return self.default
        return self.cast(raw)


class Env:
    """环境变量注册表 + 统一访问入口。

    下方每一行都是一个已登记的环境变量。业务/配置代码通过
    ``Env.SECRET_KEY.get()`` 之类的方式取值, 变量的名称与默认值只在
    这里维护一处。
    """

    FLASK_ENV = EnvVar(
        "FLASK_ENV", "development", "运行环境: development / production", as_lower
    )
    SECRET_KEY = EnvVar(
        "SECRET_KEY", "dev-insecure-secret", "Flask session 签名密钥"
    )
    ADMIN_PASSWORD = EnvVar(
        "ADMIN_PASSWORD", "", "后台管理员登录密码 (阶段2启用)"
    )
    DATABASE_URL = EnvVar(
        "DATABASE_URL", "", "PostgreSQL 连接串, 本地留空时由配置层回退 SQLite",
        required=True,
    )

    @classmethod
    def all(cls) -> List[EnvVar]:
        """返回已登记的全部变量, 便于生成 .env.example 或做启动自检。"""
        return [v for v in vars(cls).values() if isinstance(v, EnvVar)]
