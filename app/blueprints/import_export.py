from __future__ import annotations

import json
from datetime import date
from typing import Any, Literal

from flask import Blueprint, Response, abort, render_template, request
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import select

from app.db import get_db
from app.models import Subtask, Task

bp = Blueprint("import_export", __name__)


class ImportSubtask(BaseModel):
    title: str = Field(min_length=1)
    is_done: bool = False


class ImportTask(BaseModel):
    title: str = Field(min_length=1)
    description: str | None = None
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["open", "done"] = "open"
    due_date: date | None = None
    subtasks: list[ImportSubtask] = Field(default_factory=list)


class ImportPayload(BaseModel):
    tasks: list[ImportTask]


@bp.get("/import")
def import_page():
    return render_template("import_export/import.html", raw_json="", errors=None, imported_count=None)


@bp.post("/import")
def import_json():
    raw_json = request.form.get("raw_json") or ""
    try:
        data: Any = json.loads(raw_json)
    except json.JSONDecodeError as e:
        return render_template(
            "import_export/import.html",
            raw_json=raw_json,
            errors=[f"Invalid JSON: {e.msg} (line {e.lineno}, col {e.colno})"],
            imported_count=None,
        )

    try:
        payload = ImportPayload.model_validate(data)
    except ValidationError as e:
        return render_template(
            "import_export/import.html",
            raw_json=raw_json,
            errors=e.errors(include_url=False),
            imported_count=None,
        )

    db = get_db()
    imported = 0
    for t in payload.tasks:
        task = Task(
            title=t.title,
            description=t.description,
            priority=t.priority,
            status=t.status,
            due_date=t.due_date,
        )
        db.add(task)
        db.flush()  # get task.id for subtasks
        for st in t.subtasks:
            db.add(Subtask(task_id=task.id, title=st.title, is_done=st.is_done))
        imported += 1
    db.commit()

    return render_template("import_export/import.html", raw_json="", errors=None, imported_count=imported)


@bp.get("/export")
def export_json():
    db = get_db()
    tasks = db.scalars(select(Task).order_by(Task.created_at.asc())).all()
    out = {
        "tasks": [
            {
                "title": t.title,
                "description": t.description,
                "priority": t.priority,
                "status": t.status,
                "due_date": t.due_date.isoformat() if t.due_date else None,
                "subtasks": [{"title": st.title, "is_done": st.is_done} for st in t.subtasks],
            }
            for t in tasks
        ]
    }
    return Response(json.dumps(out, indent=2), mimetype="application/json")


