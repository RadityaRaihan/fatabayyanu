"""Audit log (SQLite). Hanya menyimpan hash & hasil — tidak pernah menyimpan media atau ID asli."""

from __future__ import annotations

import sqlite3
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    analysis_id   TEXT PRIMARY KEY,
    created_at    TEXT NOT NULL,
    channel       TEXT,
    user_hash     TEXT,
    media_type    TEXT NOT NULL,
    media_sha256  TEXT NOT NULL,
    fused_score   REAL,
    calibrated    REAL,
    verdict       TEXT NOT NULL,
    models        TEXT,
    processing_ms INTEGER
);
CREATE TABLE IF NOT EXISTS review_ticket (
    ticket_id   TEXT PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    reason      TEXT,
    status      TEXT NOT NULL DEFAULT 'menunggu_tinjauan'
);
"""


class AuditLog:
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.executescript(SCHEMA)
        self._lock = threading.Lock()

    def record(self, *, analysis_id: str, channel: str | None, user_hash: str | None, media_type: str,
               media_sha256: str, fused: float | None, calibrated: float | None, verdict: str,
               models: str, processing_ms: int) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO audit_log VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (analysis_id, datetime.now(UTC).isoformat(), channel, user_hash, media_type,
                 media_sha256, fused, calibrated, verdict, models, processing_ms),
            )
            self._conn.commit()

    def exists(self, analysis_id: str) -> bool:
        cur = self._conn.execute("SELECT 1 FROM audit_log WHERE analysis_id=?", (analysis_id,))
        return cur.fetchone() is not None

    def create_ticket(self, analysis_id: str, reason: str) -> str:
        ticket_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._conn.execute(
                "INSERT INTO review_ticket (ticket_id, analysis_id, created_at, reason) VALUES (?,?,?,?)",
                (ticket_id, analysis_id, datetime.now(UTC).isoformat(), reason),
            )
            self._conn.commit()
        return ticket_id

    def delete_user(self, user_hash: str) -> int:
        """Hak penghapusan data: anonimkan seluruh jejak milik pengguna."""
        with self._lock:
            cur = self._conn.execute("UPDATE audit_log SET user_hash=NULL WHERE user_hash=?", (user_hash,))
            self._conn.commit()
            return cur.rowcount

    def rows(self, table: str = "audit_log") -> list[tuple]:
        if table not in ("audit_log", "review_ticket"):
            raise ValueError("tabel tidak dikenal")
        return self._conn.execute(f"SELECT * FROM {table}").fetchall()  # noqa: S608
