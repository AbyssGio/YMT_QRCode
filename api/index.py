"""Vercel Serverless 入口。

Vercel 的 Python Runtime 会加载本文件并寻找名为 ``app`` 的 WSGI 可调用对象。
将项目根目录加入 sys.path, 以便导入 app 包。
"""
import os
import sys

# 将项目根目录 (api/ 的上级) 加入模块搜索路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402

app = create_app()
