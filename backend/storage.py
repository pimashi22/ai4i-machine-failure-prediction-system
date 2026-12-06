"""Small SQLite store for maintenance work orders."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path


def connect(path: Path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def session(path: Path):
    connection = connect(path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with session(path) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS work_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id TEXT NOT NULL,
                risk_level TEXT NOT NULL CHECK (risk_level IN ('Low', 'Medium', 'High')),
                failure_probability REAL NOT NULL CHECK (failure_probability >= 0 AND failure_probability <= 1),
                recommended_action TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'In progress', 'Completed')),
                assigned_to TEXT,
                due_date TEXT,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("CREATE INDEX IF NOT EXISTS idx_work_orders_status ON work_orders(status)")


def serialize(row):
    return dict(row) if row else None
