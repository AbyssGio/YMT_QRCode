"""预置质检图片目录。

与鱼种图片同一套下拉选图模式: 图片作为静态资源提交在
app/static/inspection/ 下, 随部署一起发布 (只读即可, 适配 Vercel
无持久磁盘)。记录只保存所选质检图片的文件名, 展示时解析为静态 URL。
新增图片: 把图片文件放进 app/static/inspection/ 即可自动出现在后台下拉框。
"""
from app.image_gallery import ImageGallery

SUBDIR = "inspection"
_gallery = ImageGallery(SUBDIR)


def catalog() -> list:
    """扫描预置质检图库, 返回 [{"name", "label"}] (按文件名排序)。"""
    return _gallery.catalog()


def is_valid(name: str) -> bool:
    """校验名称确为图库中的图片, 防止任意路径注入。"""
    return _gallery.is_valid(name)


def image_urls(names) -> list:
    """把文件名列表解析为 URL 列表 (忽略空值)。"""
    return _gallery.image_urls(names)
