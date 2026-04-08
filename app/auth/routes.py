from __future__ import annotations

import re

from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app.core.auth import (
    login_user,
    logout_user,
    safe_redirect_target,
    validate_csrf,
)
from app.core.db import execute, fetch_one


EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _normalise_email(email: str) -> str:
    return email.strip().lower()


def _validate_registration(form_data: dict) -> dict[str, str]:
    errors: dict[str, str] = {}

    if len(form_data["full_name"]) < 2:
        errors["full_name"] = "Enter your full name."

    if not EMAIL_PATTERN.fullmatch(form_data["email"]):
        errors["email"] = "Enter a valid email address."

    if len(form_data["password"]) < 8:
        errors["password"] = "Password must be at least 8 characters long."

    if form_data["password"] != form_data["confirm_password"]:
        errors["confirm_password"] = "Passwords do not match."

    return errors


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user"):
        return redirect(url_for("core.dashboard"))

    form_data = {
        "full_name": request.form.get("full_name", "").strip(),
        "email": _normalise_email(request.form.get("email", "")),
        "password": request.form.get("password", ""),
        "confirm_password": request.form.get("confirm_password", ""),
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        validate_csrf()
        errors = _validate_registration(form_data)

        existing_user = fetch_one(
            "SELECT id FROM users WHERE email = ?",
            (form_data["email"],),
        )
        if existing_user:
            errors["email"] = "An account with this email already exists."

        if not errors:
            cursor = execute(
                """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (?, ?, ?)
                """,
                (
                    form_data["full_name"],
                    form_data["email"],
                    generate_password_hash(form_data["password"]),
                ),
            )
            login_user(cursor.lastrowid)
            flash("Your account is ready. Welcome to TaskFlow.", "success")
            return redirect(
                safe_redirect_target(
                    request.form.get("next") or request.args.get("next"),
                    "core.dashboard",
                )
            )

        flash("Please correct the highlighted registration fields.", "error")

    return render_template(
        "auth/register.html",
        form_data=form_data,
        errors=errors,
        next_target=request.form.get("next") or request.args.get("next", ""),
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user"):
        return redirect(url_for("core.dashboard"))

    form_data = {
        "email": _normalise_email(request.form.get("email", "")),
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        validate_csrf()
        password = request.form.get("password", "")
        user = fetch_one(
            """
            SELECT id, full_name, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (form_data["email"],),
        )

        if user is None or not check_password_hash(user["password_hash"], password):
            errors["email"] = "Invalid email or password."
        else:
            login_user(user["id"])
            flash(f"Welcome back, {user['full_name'].split()[0]}.", "success")
            return redirect(
                safe_redirect_target(
                    request.form.get("next") or request.args.get("next"),
                    "core.dashboard",
                )
            )

        flash("The login details were not accepted.", "error")

    return render_template(
        "auth/login.html",
        form_data=form_data,
        errors=errors,
        next_target=request.form.get("next") or request.args.get("next", ""),
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():
    validate_csrf()
    logout_user()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for("core.home"))
