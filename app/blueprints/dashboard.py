from __future__ import annotations

from datetime import date, timedelta

from flask import Blueprint, render_template
from sqlalchemy import select

from app.db import get_db
from app.models import Task

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@bp.get("/")
def view():
    db = get_db()
    today = date.today()
    soon = today + timedelta(days=7)

    open_tasks = db.scalars(select(Task).where(Task.status == "open").order_by(Task.created_at.desc())).all()
    overdue = db.scalars(
        select(Task)
        .where(Task.status == "open", Task.due_date.is_not(None), Task.due_date < today)
        .order_by(Task.due_date.asc())
    ).all()
    due_soon = db.scalars(
        select(Task)
        .where(Task.status == "open", Task.due_date.is_not(None), Task.due_date >= today, Task.due_date <= soon)
        .order_by(Task.due_date.asc())
    ).all()
    high_priority = db.scalars(
        select(Task).where(Task.status == "open", Task.priority == "high").order_by(Task.due_date.asc().nulls_last())
    ).all()

    return render_template(
        "dashboard.html",
        open_tasks=open_tasks,
        overdue=overdue,
        due_soon=due_soon,
        high_priority=high_priority,
    )


