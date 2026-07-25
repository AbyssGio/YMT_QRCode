"""通用预置图库。

把某个静态子目录 (app/static/<subdir>/) 抽象为一个可选图库:
图片作为静态资源提交在仓库中, 随部署一起发布 (只读即可, 适配 Vercel
无持久磁盘)。记录只保存所选图片的文件名, 展示时解析为静态 URL。
新增图片: 把图片文件放进对应目录即可自动出现在后台下拉框。

文件名建议使用 ASCII (跨平台兼容), 中文显示名通过同目录下 _labels.json
映射。无 _labels.json 或无对应条目时退回到文件名 stem 作为 label。

鱼种图片与质检图片共用本类, 仅子目录不同。
"""
import json
import os

from flask import current_app, url_for

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


class ImageGallery:
    """基于静态子目录的预置图库。"""

    def __init__(self, subdir: str):
        self.subdir = subdir

    def _dir(self) -> str:
        return os.path.join(current_app.static_folder, self.subdir)

    def _load_labels(self) -> dict:
        """加载同目录下 _labels.json (文件名→中文显示名映射)。"""
        path = os.path.join(self._dir(), "_labels.json")
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def catalog(self) -> list:
        """扫描图库, 返回 [{"name", "label"}] (按文件名排序)。"""
        base = self._dir()
        if not os.path.isdir(base):
            return []
        labels = self._load_labels()
        items = []
        for filename in sorted(os.listdir(base)):
            stem, ext = os.path.splitext(filename)
            if ext.lower() in IMAGE_EXTS:
                label = labels.get(filename, stem)
                items.append({"name": filename, "label": label})
        return items

    def is_valid(self, name: str) -> bool:
        """校验名称确为图库中的图片, 防止任意路径注入。"""
        return any(item["name"] == name for item in self.catalog())

    def image_url(self, name: str) -> str:
        """把图片文件名解析为静态访问 URL。"""
        return url_for("static", filename=f"{self.subdir}/{name}")

    def image_urls(self, names) -> list:
        """把文件名列表解析为 URL 列表 (忽略空值)。"""
        return [self.image_url(n) for n in names if n]
