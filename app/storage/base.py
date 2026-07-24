"""Storage 抽象接口。

定义文件 (图片、二维码等) 的存储契约。本地开发用文件系统实现;
迁移到 Vercel/云服务器时新增对象存储 (如 Vercel Blob、S3) 实现即可,
业务层无需改动。
"""
from abc import ABC, abstractmethod
from typing import BinaryIO


class AbstractStorage(ABC):
    """通用文件存储接口。"""

    @abstractmethod
    def save(self, file: BinaryIO, name: str) -> str:
        """保存文件并返回其存储标识 (相对路径或对象 key)。

        :param file: 类文件对象 (二进制可读)
        :param name: 目标文件名
        """
        raise NotImplementedError

    @abstractmethod
    def url_for(self, name: str) -> str:
        """返回文件的可访问 URL。"""
        raise NotImplementedError

    @abstractmethod
    def delete(self, name: str) -> bool:
        """删除文件, 成功返回 True, 不存在返回 False。"""
        raise NotImplementedError
