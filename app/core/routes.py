from __future__ import annotations

from flask import Blueprint, g, redirect, render_template, url_for

from app.core.auth import login_required
from app.core.db import fetch_all, fetch_one


core_bp = Blueprint("core", __name__)


@core_bp.route("/")
def home():
    if g.get("user"):
        return redirect(url_for("core.dashboard"))

    platform_stats = fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM users) AS user_count,
            (SELECT COUNT(*) FROM tasks) AS task_count,
            (
                SELECT COUNT(*)
                FROM tasks
                WHERE status = 'completed'
            ) AS completed_count
        """
    )
    return render_template("landing.html", platform_stats=platform_stats)


@core_bp.route("/dashboard")
@login_required
def dashboard():
    stats = fetch_one(
        """
        SELECT
            COUNT(*) AS total_tasks,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_tasks,
            SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending_tasks,
            SUM(
                CASE
                    WHEN status = 'pending'
                    AND due_date IS NOT NULL
                    AND due_date < date('now')
                    THEN 1
                    ELSE 0
                END
            ) AS overdue_tasks
        FROM tasks
        WHERE user_id = ?
        """,
        (g.user["id"],),
    )

    upcoming_tasks = fetch_all(
        """
        SELECT id, title, status, due_date, description, updated_at
        FROM tasks
        WHERE user_id = ?
        ORDER BY
            CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
            due_date ASC,
            updated_at DESC
        LIMIT 6
        """,
        (g.user["id"],),
    )

    recent_tasks = fetch_all(
        """
        SELECT id, title, status, due_date, description, updated_at
        FROM tasks
        WHERE user_id = ?
        ORDER BY updated_at DESC
        LIMIT 4
        """,
        (g.user["id"],),
    )

    total_tasks = stats["total_tasks"] or 0
    completed_tasks = stats["completed_tasks"] or 0
    completion_rate = int((completed_tasks / total_tasks) * 100) if total_tasks else 0

    return render_template(
        "dashboard.html",
        stats=stats,
        upcoming_tasks=upcoming_tasks,
        recent_tasks=recent_tasks,
        completion_rate=completion_rate,
        empty_task={},
    )


@core_bp.route("/health")
def health():
    return {"status": "ok", "service": "taskflow"}
