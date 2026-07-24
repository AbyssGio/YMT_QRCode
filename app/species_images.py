"""预置鱼种图片目录。

图片作为静态资源提交在 app/static/species/ 下, 随部署一起发布 (只读即可,
适配 Vercel 无持久磁盘)。记录只保存所选图片的文件名, 展示时解析为静态 URL。
新增图片: 把图片文件放进 app/static/species/ 即可自动出现在后台下拉框。

底层复用通用 ImageGallery, 本模块保留原有函数式接口不变。
"""
from app.image_gallery import ImageGallery

SUBDIR = "species"
_gallery = ImageGallery(SUBDIR)


def catalog() -> list:
    """扫描预置图库, 返回 [{"name", "label"}] (按文件名排序)。"""
    return _gallery.catalog()


def is_valid(name: str) -> bool:
    """校验名称确为图库中的图片, 防止任意路径注入。"""
    return _gallery.is_valid(name)


def image_url(name: str) -> str:
    """把图片文件名解析为静态访问 URL。"""
    return _gallery.image_url(name)


def image_urls(names) -> list:
    """把文件名列表解析为 URL 列表 (忽略空值)。"""
    return _gallery.image_urls(names)
