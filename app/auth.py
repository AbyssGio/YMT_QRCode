"""后台认证。

单管理员密码模式: 管理员密码来自环境变量 ADMIN_PASSWORD (经配置层注入),
校验通过后在 Flask session 中置位登录标记。session 基于签名 Cookie,
无需服务端存储, 天然适配 Vercel Serverless 等无状态部署。

对外暴露:
- ``is_authenticated()``  当前会话是否已登录
- ``sign_in(password)``   校验密码并登录, 成功返回 True
- ``sign_out()``          清除登录标记
- ``login_required``      保护视图的装饰器, 未登录重定向到登录页
"""
import hmac
from functools import wraps

from flask import current_app, flash, redirect, request, session, url_for

# session 中标记登录状态的键
SESSION_KEY = "is_admin"


def is_authenticated() -> bool:
    """判断当前会话是否为已登录管理员。"""
    return bool(session.get(SESSION_KEY))


def sign_in(password: str) -> bool:
    """校验密码并登录。

    密码与配置中的 ADMIN_PASSWORD 比对; 未配置 (空) 时一律拒绝, 避免
    空密码被绕过。比对使用 hmac.compare_digest 做定长比较, 抵御时序攻击。
    """
    expected = current_app.config.get("ADMIN_PASSWORD", "")
    if not expected:
        return False
    if hmac.compare_digest(str(password), str(expected)):
        session[SESSION_KEY] = True
        session.permanent = True
        return True
    return False


def sign_out() -> None:
    """退出登录, 清除会话标记。"""
    session.pop(SESSION_KEY, None)


def login_required(view):
    """视图装饰器: 要求已登录, 否则重定向到登录页并带上 next。"""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_authenticated():
            flash("请先登录", "warning")
            return redirect(url_for("admin.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped
