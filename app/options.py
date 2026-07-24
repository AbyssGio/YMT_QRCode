"""可选项集中加载与校验。

所有后台下拉框的候选值与品牌名统一存放在 app/data/options.json,
本模块提供读取入口。每次调用都重新读文件, 因此直接修改 JSON 即可
生效, 无需重启服务 (便于后续维护增删)。
"""
import json
import os

from flask import current_app

FILENAME = "options.json"


def _path() -> str:
    """options.json 的绝对路径 (位于 app 包内的 data 目录)。"""
    return os.path.join(current_app.root_path, "data", FILENAME)


def load() -> dict:
    """读取并解析 options.json, 失败时返回空字典。"""
    try:
        with open(_path(), encoding="utf-8") as fp:
            return json.load(fp)
    except (OSError, ValueError):
        return {}


def brand_name() -> str:
    """品牌名 (无 logo 时的回退文字)。"""
    return load().get("brand_name", "鱼类商品溯源")


def farming_methods() -> list:
    return list(load().get("farming_methods", []))


def provinces() -> list:
    return list(load().get("provinces", []))


def bases() -> list:
    return list(load().get("bases", []))


def growth_cycles() -> list:
    return list(load().get("growth_cycles", []))


def is_valid(key: str, value: str) -> bool:
    """校验 value 是否属于 options.json 中 key 对应的白名单列表。"""
    return value in load().get(key, [])
