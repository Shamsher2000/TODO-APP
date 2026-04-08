from __future__ import annotations

import secrets
from functools import wraps
from urllib.parse import urlparse

from flask import abort, g, redirect, request, session, url_for

from app.core.db import fetch_one


def login_user(user_id: int) -> None:
    session.clear()
    session["user_id"] = user_id
    session["_csrf_token"] = secrets.token_urlsafe(32)


def logout_user() -> None:
    session.clear()


def get_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf() -> None:
    token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    session_token = session.get("_csrf_token")

    if not token or not session_token:
        abort(400, description="Your form session expired. Refresh the page and try again.")

    if not secrets.compare_digest(token, session_token):
        abort(400, description="Your security token is invalid. Refresh the page and try again.")


def safe_redirect_target(target: str | None, default_endpoint: str) -> str:
    if not target:
        return url_for(default_endpoint)

    parsed = urlparse(target)
    if parsed.netloc or not parsed.path.startswith("/"):
        return url_for(default_endpoint)

    return target


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.get("user") is None:
            next_target = request.full_path if request.query_string else request.path
            return redirect(url_for("auth.login", next=next_target))
        return view(*args, **kwargs)

    return wrapped_view


def init_auth(app) -> None:
    @app.before_request
    def load_logged_in_user() -> None:
        user_id = session.get("user_id")
        g.user = None

        if user_id:
            g.user = fetch_one(
                """
                SELECT id, full_name, email, created_at
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            )

    @app.context_processor
    def inject_template_values():
        return {
            "current_user": g.get("user"),
            "csrf_token": get_csrf_token,
        }
