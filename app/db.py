from __future__ import annotations

from typing import Optional

from flask import Flask, current_app, g
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker


def _create_engine(database_url: str) -> Engine:
    # For SQLite, allow usage across threads (Flask dev server).
    connect_args = {}
    if database_url.startswith("sqlite:"):
        connect_args = {"check_same_thread": False}
    return create_engine(database_url, future=True, connect_args=connect_args)


def init_db(app: Flask) -> None:
    database_url = app.config["DATABASE_URL"]
    app.extensions["engine"] = _create_engine(database_url)
    app.extensions["SessionLocal"] = sessionmaker(
        bind=app.extensions["engine"],
        autoflush=False,
        autocommit=False,
        future=True,
    )


def get_db() -> Session:
    db: Optional[Session] = g.get("db")
    if db is None:
        SessionLocal = current_app.extensions["SessionLocal"]
        db = SessionLocal()
        g.db = db
    return db


def close_db(_exc: BaseException | None = None) -> None:
    db: Optional[Session] = g.pop("db", None)
    if db is not None:
        db.close()


