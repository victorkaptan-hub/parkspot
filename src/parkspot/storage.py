"""Сховище даних на SQLite."""
import sqlite3
from datetime import datetime
from typing import List, Optional

from .models import Reservation, ReservationStatus, Space, SpaceKind

SCHEMA = """
CREATE TABLE IF NOT EXISTS spaces (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    number  TEXT NOT NULL UNIQUE,
    kind    TEXT NOT NULL,
    rate    INTEGER NOT NULL,
    active  INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS reservations (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    space_id  INTEGER NOT NULL REFERENCES spaces(id),
    plate     TEXT NOT NULL,
    start_at  TEXT NOT NULL,
    end_at    TEXT NOT NULL,
    price     INTEGER NOT NULL,
    status    TEXT NOT NULL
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

    def list_spaces(self) -> List[Space]:
        rows = self._conn.execute("SELECT * FROM spaces ORDER BY id").fetchall()
        return [Space(row["number"], SpaceKind(row["kind"]), row["rate"],
                      bool(row["active"]), row["id"]) for row in rows]

    def add_reservation(self, res: Reservation) -> Reservation:
        cur = self._conn.execute(
            "INSERT INTO reservations (space_id, plate, start_at, end_at, price, status) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (res.space_id, res.plate, res.start.isoformat(timespec="seconds"),
             res.end.isoformat(timespec="seconds"), res.price, res.status.value),
        )
        self._conn.commit()
        res.id = cur.lastrowid
        return res

    def get_reservation(self, reservation_id: int) -> Optional[Reservation]:
        row = self._conn.execute("SELECT * FROM reservations WHERE id = ?",
                                 (reservation_id,)).fetchone()
        if row is None:
            return None
        return Reservation(row["space_id"], row["plate"], datetime.fromisoformat(row["start_at"]),
                           datetime.fromisoformat(row["end_at"]), row["price"],
                           ReservationStatus(row["status"]), row["id"])

    def active_for_space(self, space_id: int) -> List[Reservation]:
        rows = self._conn.execute(
            "SELECT * FROM reservations WHERE space_id = ? AND status = ? ORDER BY start_at",
            (space_id, ReservationStatus.ACTIVE.value),
        ).fetchall()
        return [Reservation(row["space_id"], row["plate"], datetime.fromisoformat(row["start_at"]),
                            datetime.fromisoformat(row["end_at"]), row["price"],
                            ReservationStatus(row["status"]), row["id"]) for row in rows]

    def list_by_plate(self, plate: str) -> List[Reservation]:
        rows = self._conn.execute(
            "SELECT * FROM reservations WHERE plate = ? ORDER BY start_at", (plate,)
        ).fetchall()
        return [Reservation(row["space_id"], row["plate"], datetime.fromisoformat(row["start_at"]),
                            datetime.fromisoformat(row["end_at"]), row["price"],
                            ReservationStatus(row["status"]), row["id"]) for row in rows]

    def count_active_by_plate(self, plate: str, now: datetime) -> int:
        row = self._conn.execute(
            "SELECT COUNT(*) AS n FROM reservations WHERE plate = ? AND status = ? AND end_at > ?",
            (plate, ReservationStatus.ACTIVE.value, now.isoformat(timespec="seconds")),
        ).fetchone()
        return row["n"]

    def set_reservation_status(self, reservation_id: int, status: ReservationStatus):
        self._conn.execute("UPDATE reservations SET status = ? WHERE id = ?",
                           (status.value, reservation_id))
        self._conn.commit()
        return self.get_reservation(reservation_id)

    def close(self):
        self._conn.close()
