"""Сховище даних на SQLite."""
import sqlite3
from typing import Optional

from .models import Space, SpaceKind

SCHEMA = """
CREATE TABLE IF NOT EXISTS spaces (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    number  TEXT NOT NULL UNIQUE,
    kind    TEXT NOT NULL,
    rate    INTEGER NOT NULL,
    active  INTEGER NOT NULL DEFAULT 1
);
"""


class SqliteRepository:
    def __init__(self, path=":memory:"):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)

    def add_space(self, space: Space) -> Space:
        cur = self._conn.execute(
            "INSERT INTO spaces (number, kind, rate, active) VALUES (?, ?, ?, ?)",
            (space.number, space.kind.value, space.rate, int(space.active)),
        )
        self._conn.commit()
        space.id = cur.lastrowid
        return space

    def get_space(self, space_id: int) -> Optional[Space]:
        row = self._conn.execute("SELECT * FROM spaces WHERE id = ?", (space_id,)).fetchone()
        if row is None:
            return None
        return Space(row["number"], SpaceKind(row["kind"]), row["rate"],
                     bool(row["active"]), row["id"])

    def find_space_by_number(self, number: str) -> Optional[Space]:
        row = self._conn.execute("SELECT * FROM spaces WHERE number = ?", (number,)).fetchone()
        if row is None:
            return None
        return Space(row["number"], SpaceKind(row["kind"]), row["rate"],
                     bool(row["active"]), row["id"])

    def close(self):
        self._conn.close()
