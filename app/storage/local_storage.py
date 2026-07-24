"""本地文件系统存储实现。

将文件保存到 app/static/uploads/ 下, 通过 Flask 静态路由对外提供。
注意: Vercel Serverless 文件系统是临时的, 生产环境应改用对象存储
实现 (见路线图阶段 5)。
"""
import os
import shutil
from typing import BinaryIO

from .base import AbstractStorage


class LocalStorage(AbstractStorage):
    """基于本地磁盘的存储。"""

    def __init__(self, base_dir: str, url_prefix: str = "/static/uploads"):
        """
        :param base_dir: 文件保存的绝对目录路径
        :param url_prefix: 对外访问的 URL 前缀
        """
        self.base_dir = base_dir
        self.url_prefix = url_prefix.rstrip("/")
        os.makedirs(self.base_dir, exist_ok=True)

    def _path(self, name: str) -> str:
        # 仅取文件名部分, 防止路径穿越
        safe_name = os.path.basename(name)
        return os.path.join(self.base_dir, safe_name)

    def save(self, file: BinaryIO, name: str) -> str:
        safe_name = os.path.basename(name)
        dest = self._path(safe_name)
        with open(dest, "wb") as out:
            shutil.copyfileobj(file, out)
        return safe_name

    def url_for(self, name: str) -> str:
        return f"{self.url_prefix}/{os.path.basename(name)}"

    def delete(self, name: str) -> bool:
        path = self._path(name)
        if not os.path.exists(path):
            return False
        os.remove(path)
        return True
