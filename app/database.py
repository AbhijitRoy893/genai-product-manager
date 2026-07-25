"""
Persistence layer using SQLite.

The original prototype stored everything in a plain Python dict, which
meant every product vanished the moment the app restarted. This module
gives the project real, file-backed persistence with zero external
dependencies (SQLite ships with Python).
"""

import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from app.config import settings


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    _ensure_parent_dir(settings.db_path)
    conn = sqlite3.connect(settings.db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY,
                name       TEXT NOT NULL,
                price      REAL NOT NULL CHECK (price > 0)
            )
            """
        )
