"""公开溯源展示蓝图。

面向游客 (无需登录): 首页、健康检查、批次号查询与溯源详情展示页。
溯源页字段全部只读展示; 二维码由后台 (admin_bp) 生成, 此处不涉及。
"""
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for

from app.container import get_fish_service
from app.species_images import image_urls as species_image_urls
from app.inspection_images import image_urls as inspection_image_urls

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def index():
    """首页: 提供批次号查询入口。"""
    return render_template("index.html", title="鱼类商品溯源")


@public_bp.route("/health")
def health():
    """健康检查, 便于部署平台探活。"""
    return jsonify({"status": "ok"})


@public_bp.route("/lookup")
def lookup():
    """按批次号查询, 命中跳转溯源页, 未命中回首页提示。"""
    batch_no = (request.args.get("batch_no") or "").strip()
    if not batch_no:
        flash("请输入批次号", "warning")
        return redirect(url_for("public.index"))
    product = get_fish_service().get_by_batch(batch_no)
    if product is None:
        flash(f"未找到批次号: {batch_no}", "warning")
        return redirect(url_for("public.index"))
    return redirect(url_for("public.trace", product_id=product.id))


@public_bp.route("/trace/<product_id>")
def trace(product_id: str):
    """溯源展示详情页 (供扫码/直接访问)。"""
    product = get_fish_service().get(product_id)
    if product is None:
        abort(404)
    image_urls = species_image_urls(product.images or [])
    inspection_urls = inspection_image_urls([product.inspection_image])
    return render_template(
        "public/trace.html",
        title=f"溯源 · {product.product_name}",
        product=product,
        image_urls=image_urls,
        inspection_image_url=inspection_urls[0] if inspection_urls else None,
    )
