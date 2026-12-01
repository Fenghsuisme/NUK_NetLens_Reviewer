"""Read-only access to the clinic database shared with the PHP web app."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from .config import load


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(load().db_path), timeout=5)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def due_reminders(window_start: str, window_end: str) -> list[sqlite3.Row]:
    with connect() as conn:
        return conn.execute(
            """SELECT a.id, a.slot_time, a.doctor, a.queue_no, p.name, p.phone
                 FROM appointments a JOIN patients p ON p.id = a.patient_id
                WHERE a.status = 'booked' AND a.reminded_at IS NULL
                  AND a.slot_time BETWEEN ? AND ?""",
            (window_start, window_end),
        ).fetchall()


def mark_reminded(appointment_id: int, at: str) -> None:
    with connect() as conn:
        conn.execute("UPDATE appointments SET reminded_at = ? WHERE id = ?", (at, appointment_id))
        conn.commit()


def report_owner(report_id: int) -> sqlite3.Row | None:
    with connect() as conn:
        return conn.execute(
            """SELECT r.id, r.title, r.file_name, p.chart_no, p.name
                 FROM lab_reports r JOIN patients p ON p.id = r.patient_id WHERE r.id = ?""",
            (report_id,),
        ).fetchone()


def stats() -> dict:
    with connect() as conn:
        counts = dict(conn.execute("SELECT status, COUNT(*) FROM appointments GROUP BY status").fetchall())
    return {"appointments": counts, "sqlite_module": sqlite3.version, "sqlite_library": sqlite3.sqlite_version}
