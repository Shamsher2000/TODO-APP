from __future__ import annotations

from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app.core.auth import login_required, safe_redirect_target, validate_csrf
from app.core.db import execute, fetch_all, fetch_one


VALID_STATUSES = {"pending", "completed"}
VALID_SORTS = {
    "due_asc": """
        CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
        due_date ASC,
        updated_at DESC
    """,
    "due_desc": """
        CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
        due_date DESC,
        updated_at DESC
    """,
    "updated_desc": "updated_at DESC",
    "created_desc": "created_at DESC",
}

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _get_task_or_404(task_id: int):
    task = fetch_one(
        """
        SELECT id, user_id, title, description, due_date, status, created_at, updated_at
        FROM tasks
        WHERE id = ? AND user_id = ?
        """,
        (task_id, g.user["id"]),
    )
    if task is None:
        abort(404)
    return task


def _task_form_data(source) -> tuple[dict, dict[str, str]]:
    task_data = {
        "title": source.get("title", "").strip(),
        "description": source.get("description", "").strip(),
        "due_date": source.get("due_date", "").strip(),
        "status": source.get("status", "pending").strip() or "pending",
    }
    errors: dict[str, str] = {}

    if len(task_data["title"]) < 3:
        errors["title"] = "Task title should be at least 3 characters long."
    elif len(task_data["title"]) > 120:
        errors["title"] = "Task title should stay under 120 characters."

    if len(task_data["description"]) > 1000:
        errors["description"] = "Description should stay under 1000 characters."

    if task_data["status"] not in VALID_STATUSES:
        errors["status"] = "Choose a valid task status."

    if task_data["due_date"]:
        try:
            datetime.strptime(task_data["due_date"], "%Y-%m-%d")
        except ValueError:
            errors["due_date"] = "Use a valid due date."

    return task_data, errors


def _status_counts(user_id: int):
    return fetch_one(
        """
        SELECT
            COUNT(*) AS total_tasks,
            SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending_tasks,
            SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_tasks
        FROM tasks
        WHERE user_id = ?
        """,
        (user_id,),
    )


@tasks_bp.route("/", methods=["GET"])
@login_required
def index():
    search_query = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "all").strip()
    sort_key = request.args.get("sort", "due_asc").strip()

    where_clauses = ["user_id = ?"]
    params: list[str | int] = [g.user["id"]]

    if status_filter in VALID_STATUSES:
        where_clauses.append("status = ?")
        params.append(status_filter)
    else:
        status_filter = "all"

    if search_query:
        where_clauses.append("(title LIKE ? OR description LIKE ?)")
        like_query = f"%{search_query}%"
        params.extend([like_query, like_query])

    order_by = VALID_SORTS.get(sort_key, VALID_SORTS["due_asc"])

    tasks = fetch_all(
        f"""
        SELECT id, title, description, due_date, status, created_at, updated_at
        FROM tasks
        WHERE {' AND '.join(where_clauses)}
        ORDER BY {order_by}
        """,
        tuple(params),
    )

    return render_template(
        "tasks/index.html",
        tasks=tasks,
        counts=_status_counts(g.user["id"]),
        filters={
            "q": search_query,
            "status": status_filter,
            "sort": sort_key if sort_key in VALID_SORTS else "due_asc",
        },
        form_data={"status": "pending"},
        errors={},
    )


@tasks_bp.route("/", methods=["POST"])
@login_required
def create():
    validate_csrf()
    task_data, errors = _task_form_data(request.form)

    if errors:
        flash("The task could not be saved. Review the form fields and try again.", "error")
        search_query = request.args.get("q", "").strip()
        status_filter = request.args.get("status", "all").strip()
        sort_key = request.args.get("sort", "due_asc").strip()
        tasks = fetch_all(
            """
            SELECT id, title, description, due_date, status, created_at, updated_at
            FROM tasks
            WHERE user_id = ?
            ORDER BY
                CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
                due_date ASC,
                updated_at DESC
            """,
            (g.user["id"],),
        )
        return (
            render_template(
                "tasks/index.html",
                tasks=tasks,
                counts=_status_counts(g.user["id"]),
                filters={
                    "q": search_query,
                    "status": status_filter if status_filter in VALID_STATUSES else "all",
                    "sort": sort_key if sort_key in VALID_SORTS else "due_asc",
                },
                form_data=task_data,
                errors=errors,
            ),
            400,
        )

    execute(
        """
        INSERT INTO tasks (user_id, title, description, due_date, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            g.user["id"],
            task_data["title"],
            task_data["description"],
            task_data["due_date"] or None,
            task_data["status"],
        ),
    )
    flash("Task created successfully.", "success")
    return redirect(
        safe_redirect_target(request.form.get("redirect_to"), "tasks.index")
    )


@tasks_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id: int):
    task = _get_task_or_404(task_id)

    if request.method == "POST":
        validate_csrf()
        task_data, errors = _task_form_data(request.form)

        if errors:
            flash("The task could not be updated. Review the form fields and try again.", "error")
            return (
                render_template(
                    "tasks/edit.html",
                    task=task,
                    form_data=task_data,
                    errors=errors,
                ),
                400,
            )

        execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, due_date = ?, status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND user_id = ?
            """,
            (
                task_data["title"],
                task_data["description"],
                task_data["due_date"] or None,
                task_data["status"],
                task_id,
                g.user["id"],
            ),
        )
        flash("Task updated successfully.", "success")
        return redirect(url_for("tasks.index"))

    return render_template(
        "tasks/edit.html",
        task=task,
        form_data=dict(task),
        errors={},
    )


@tasks_bp.route("/<int:task_id>/status", methods=["POST"])
@login_required
def update_status(task_id: int):
    validate_csrf()
    _get_task_or_404(task_id)

    target_status = request.form.get("status", "").strip()
    if target_status not in VALID_STATUSES:
        abort(400, description="The requested task status is invalid.")

    execute(
        """
        UPDATE tasks
        SET status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
        """,
        (target_status, task_id, g.user["id"]),
    )
    flash("Task status updated.", "success")
    return redirect(
        safe_redirect_target(request.form.get("redirect_to"), "tasks.index")
    )


@tasks_bp.route("/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id: int):
    validate_csrf()
    _get_task_or_404(task_id)
    execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, g.user["id"]),
    )
    flash("Task deleted successfully.", "success")
    return redirect(
        safe_redirect_target(request.form.get("redirect_to"), "tasks.index")
    )
