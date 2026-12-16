"""Load generated calls into the raw table, one day at a time and idempotently."""

from __future__ import annotations

import logging
import os
from datetime import date

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    delete,
    func,
    insert,
    select,
)
from sqlalchemy.engine import Engine

from callcenter.generate import Call

logger = logging.getLogger(__name__)

DEFAULT_URL = "postgresql+psycopg2://analytics:analytics@localhost:5432/callcenter"

metadata = MetaData()

raw_calls = Table(
    "raw_calls",
    metadata,
    Column("call_id", String(36), primary_key=True),
    Column("call_date", Date, nullable=False, index=True),
    Column("started_at", DateTime, nullable=False),
    Column("duration_seconds", Integer, nullable=False),
    Column("intent", String(32), nullable=False),
    Column("channel", String(16), nullable=False),
    Column("outcome", String(32), nullable=False),
    Column("sentiment_score", Float, nullable=False),
)


def get_engine(url: str | None = None) -> Engine:
    return create_engine(url or os.getenv("DATABASE_URL", DEFAULT_URL), future=True)


def init_db(engine: Engine) -> None:
    metadata.create_all(engine)


def load_day(engine: Engine, day: date, calls: list[Call]) -> int:
    """Replace all rows for `day` with `calls` in a single transaction."""
    with engine.begin() as conn:
        conn.execute(delete(raw_calls).where(raw_calls.c.call_date == day))
        if calls:
            conn.execute(insert(raw_calls), [call.as_dict() for call in calls])
    logger.info("Loaded %d calls for %s", len(calls), day)
    return len(calls)


def count_day(engine: Engine, day: date) -> int:
    with engine.connect() as conn:
        return conn.execute(
            select(func.count()).select_from(raw_calls).where(raw_calls.c.call_date == day)
        ).scalar_one()
