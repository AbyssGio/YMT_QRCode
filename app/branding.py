"""品牌 logo 解析。

约定把 logo 文件放在 app/static/brand/ 下并命名为 logo.<ext>。
本模块负责在其中查找 logo 并解析为静态 URL, 供模板判断显示图片还是
回退文字。品牌名本身由 app.options.brand_name() 提供。
"""
import os

from flask import current_app, url_for

SUBDIR = "brand"
# 按优先级尝试的 logo 文件名 (svg 最优, 矢量清晰)
LOGO_CANDIDATES = ["logo.svg", "logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]


def logo_url():
    """返回 brand 目录下 logo 的静态 URL; 不存在则返回 None。"""
    base = os.path.join(current_app.static_folder, SUBDIR)
    if not os.path.isdir(base):
        return None
    for filename in LOGO_CANDIDATES:
        if os.path.exists(os.path.join(base, filename)):
            return url_for("static", filename=f"{SUBDIR}/{filename}")
    return None
