from __future__ import annotations

from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, url_for
from sqlalchemy import select

from app.db import get_db
from app.models import Subtask, Task

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _parse_due_date(value: str | None) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value)


@bp.get("/")
def list_tasks():
    db = get_db()
    tasks = db.scalars(select(Task).order_by(Task.created_at.desc())).all()
    return render_template("tasks/list.html", tasks=tasks)


@bp.post("/")
def create_task():
    db = get_db()
    title = (request.form.get("title") or "").strip()
    if not title:
        abort(400, "Title is required")

    task = Task(
        title=title,
        description=(request.form.get("description") or "").strip() or None,
        priority=(request.form.get("priority") or "medium"),
        status=(request.form.get("status") or "open"),
        due_date=_parse_due_date(request.form.get("due_date")),
    )
    db.add(task)
    db.commit()

    # HTMX: if request expects partial, return the row; else redirect.
    if request.headers.get("HX-Request") == "true":
        return render_template("tasks/_task_row.html", task=task)
    return redirect(url_for("tasks.list_tasks"))


@bp.get("/<int:task_id>")
def detail(task_id: int):
    db = get_db()
    task = db.get(Task, task_id)
    if not task:
        abort(404)
    return render_template("tasks/detail.html", task=task)


@bp.post("/<int:task_id>/update")
def update_task(task_id: int):
    db = get_db()
    task = db.get(Task, task_id)
    if not task:
        abort(404)

    title = (request.form.get("title") or "").strip()
    if not title:
        abort(400, "Title is required")

    task.title = title
    task.description = (request.form.get("description") or "").strip() or None
    task.priority = (request.form.get("priority") or "medium")
    task.status = (request.form.get("status") or "open")
    task.due_date = _parse_due_date(request.form.get("due_date"))
    db.commit()

    if request.headers.get("HX-Request") == "true":
        return render_template("tasks/_task_header.html", task=task)
    return redirect(url_for("tasks.detail", task_id=task.id))


@bp.post("/<int:task_id>/delete")
def delete_task(task_id: int):
    db = get_db()
    task = db.get(Task, task_id)
    if not task:
        abort(404)
    db.delete(task)
    db.commit()
    if request.headers.get("HX-Request") == "true":
        return ""
    return redirect(url_for("tasks.list_tasks"))


@bp.post("/<int:task_id>/subtasks")
def create_subtask(task_id: int):
    db = get_db()
    task = db.get(Task, task_id)
    if not task:
        abort(404)
    title = (request.form.get("title") or "").strip()
    if not title:
        abort(400, "Subtask title is required")

    subtask = Subtask(task_id=task.id, title=title, is_done=False)
    db.add(subtask)
    db.commit()

    return render_template("tasks/_subtask_row.html", subtask=subtask)


@bp.post("/subtasks/<int:subtask_id>/toggle")
def toggle_subtask(subtask_id: int):
    db = get_db()
    subtask = db.get(Subtask, subtask_id)
    if not subtask:
        abort(404)
    subtask.is_done = not subtask.is_done
    db.commit()
    return render_template("tasks/_subtask_row.html", subtask=subtask)


@bp.post("/subtasks/<int:subtask_id>/delete")
def delete_subtask(subtask_id: int):
    db = get_db()
    subtask = db.get(Subtask, subtask_id)
    if not subtask:
        abort(404)
    db.delete(subtask)
    db.commit()
    return ""


