"""后台管理蓝图。

阶段 2: 单管理员密码登录 + 登录保护 (login/logout + login_required)。
阶段 3: 鱼类数据的增删改查 (列表/表单 + 预置鱼种图片选择), 全部位于登录保护区内。

视图只依赖 container 提供的 Service, 不直接触碰持久化实现。
"""
from flask import (
    Blueprint,
    Response,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.auth import login_required, sign_in, sign_out
from app.container import get_fish_service
from app.services.fish_service import DuplicateBatchError
from app.services.qr_service import QrService
from app import options
from app.inspection_images import catalog as inspection_catalog
from app.inspection_images import is_valid as inspection_image_valid
from app.species_images import catalog as species_catalog
from app.species_images import is_valid as species_image_valid

admin_bp = Blueprint("admin", __name__)


# --------------------------------------------------------------------------
# 认证
# --------------------------------------------------------------------------
@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """管理员登录: GET 显示表单, POST 校验密码。"""
    if request.method == "POST":
        password = request.form.get("password", "")
        if sign_in(password):
            flash("登录成功", "success")
            # 仅接受站内相对路径, 防止开放重定向
            next_url = request.form.get("next", "")
            if not next_url.startswith("/"):
                next_url = url_for("admin.dashboard")
            return redirect(next_url)
        flash("密码错误, 或尚未配置管理员密码", "danger")

    return render_template(
        "admin/login.html", title="后台登录", next=request.args.get("next", "")
    )


@admin_bp.route("/logout", methods=["POST"])
def logout():
    """退出登录。"""
    sign_out()
    flash("已退出登录", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@login_required
def dashboard():
    """后台首页 (需登录)。"""
    return render_template("admin/dashboard.html", title="后台管理")


# --------------------------------------------------------------------------
# 鱼类数据 CRUD
# --------------------------------------------------------------------------
@admin_bp.route("/fish")
@login_required
def fish_list():
    """鱼类商品列表。"""
    products = get_fish_service().list_all()
    return render_template("admin/fish_list.html", title="鱼类数据管理", products=products)


@admin_bp.route("/fish/new", methods=["GET", "POST"])
@login_required
def fish_new():
    """新增鱼类商品。"""
    if request.method == "POST":
        data = _parse_form(request.form)
        data["images"] = _selected_images(request.form)
        try:
            get_fish_service().create(data)
        except DuplicateBatchError as exc:
            flash(str(exc), "danger")
            return _render_form("新增鱼类", _form_from_request(request.form), None)
        flash("创建成功", "success")
        return redirect(url_for("admin.fish_list"))

    return _render_form("新增鱼类", _form_from_request({}), None)


@admin_bp.route("/fish/<product_id>/edit", methods=["GET", "POST"])
@login_required
def fish_edit(product_id: str):
    """编辑鱼类商品。"""
    service = get_fish_service()
    product = service.get(product_id)
    if product is None:
        abort(404)

    if request.method == "POST":
        data = _parse_form(request.form)
        data["images"] = _selected_images(request.form)
        try:
            service.update(product_id, data)
        except DuplicateBatchError as exc:
            flash(str(exc), "danger")
            return _render_form("编辑鱼类", _form_from_request(request.form), product)
        flash("更新成功", "success")
        return redirect(url_for("admin.fish_list"))

    return _render_form("编辑鱼类", _form_from_product(product), product)


@admin_bp.route("/fish/<product_id>/delete", methods=["POST"])
@login_required
def fish_delete(product_id: str):
    """删除鱼类商品 (预置图片为共享静态资源, 不随记录删除)。"""
    service = get_fish_service()
    if service.get(product_id) is None:
        abort(404)
    service.delete(product_id)
    flash("已删除", "info")
    return redirect(url_for("admin.fish_list"))


@admin_bp.route("/fish/<product_id>/qrcode.png")
@login_required
def fish_qrcode(product_id: str):
    """生成指向该批次公开溯源页的二维码 (PNG, 实时生成不落盘)。"""
    product = get_fish_service().get(product_id)
    if product is None:
        abort(404)
    trace_url = url_for("public.trace", product_id=product.id, _external=True)
    png = QrService.render_png(trace_url)
    return Response(png, mimetype="image/png")


# --------------------------------------------------------------------------
# 表单与图片处理辅助
# --------------------------------------------------------------------------
def _render_form(title: str, form: dict, product):
    """渲染鱼类表单, 统一注入各下拉选项与预置图库。"""
    return render_template(
        "admin/fish_form.html",
        title=title,
        form=form,
        product=product,
        species_images=species_catalog(),
        inspection_images=inspection_catalog(),
        farming_methods=options.farming_methods(),
        provinces=options.provinces(),
        bases=options.bases(),
        growth_cycles=options.growth_cycles(),
    )


def _parse_form(form) -> dict:
    """把提交的表单解析成 Service 可用的数据字典。

    下拉类字段 (养殖方式/产地/基地地址/生长周期) 一律按 options.json
    白名单校验, 非法值归为 None; 质检图片经预置图库校验。
    """

    def _text(key):
        value = (form.get(key) or "").strip()
        return value or None

    def _option(key, options_key):
        value = (form.get(key) or "").strip()
        return value if value and options.is_valid(options_key, value) else None

    inspection_image = (form.get("inspection_image") or "").strip()
    if not (inspection_image and inspection_image_valid(inspection_image)):
        inspection_image = None

    return {
        "product_name": (form.get("product_name") or "").strip(),
        "species": _text("species"),
        "batch_no": (form.get("batch_no") or "").strip(),
        "origin": _option("origin", "provinces"),
        "farm": _option("farm", "bases"),
        "growth_cycle": _option("growth_cycle", "growth_cycles"),
        "farming_method": _option("farming_method", "farming_methods"),
        "inspection_image": inspection_image,
    }


def _selected_images(form) -> list:
    """读取表单选择的预置鱼种图片, 校验后返回名称列表 (至多一张)。"""
    name = (form.get("species_image") or "").strip()
    if name and species_image_valid(name):
        return [name]
    return []


def _form_from_request(form) -> dict:
    """从提交的表单构造模板回显用的视图模型 (保留原始输入)。"""
    keys = [
        "product_name", "species", "batch_no", "origin", "farm",
        "growth_cycle", "farming_method", "inspection_image", "species_image",
    ]
    return {key: (form.get(key) or "") for key in keys}


def _form_from_product(product) -> dict:
    """从已有记录构造模板回显用的视图模型。"""
    images = product.images or []
    return {
        "product_name": product.product_name or "",
        "species": product.species or "",
        "batch_no": product.batch_no or "",
        "origin": product.origin or "",
        "farm": product.farm or "",
        "growth_cycle": product.growth_cycle or "",
        "farming_method": product.farming_method or "",
        "inspection_image": product.inspection_image or "",
        "species_image": images[0] if images else "",
    }
