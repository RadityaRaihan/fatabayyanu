"""Penyimpanan media sementara dengan penghapusan otomatis (Hifz al-'Irdh, amanah data).

Dua lapis perlindungan:
  1. Context manager `hold()` menghapus file segera setelah analisis selesai (juga saat error).
  2. `sweep_expired()` menghapus file yang melewati TTL (mis. bila proses crash di tengah jalan);
     dijalankan berkala oleh API.
"""

from __future__ import annotations

import os
import secrets
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path


class TTLMediaStorage:
    def __init__(self, root: str | Path, ttl_seconds: int = 600):
        self.root = Path(root)
        self.ttl = ttl_seconds
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, data: bytes, suffix: str = "") -> Path:
        safe_suffix = suffix if suffix.startswith(".") and suffix[1:].isalnum() and len(suffix) <= 6 else ""
        path = self.root / f"{secrets.token_hex(16)}{safe_suffix}"  # nama acak, bukan nama asli file
        path.write_bytes(data)
        return path

    @staticmethod
    def delete(path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except PermissionError:  # Windows: file masih dibuka proses lain; sweeper akan membersihkan
            pass

    @contextmanager
    def hold(self, data: bytes, suffix: str = "") -> Iterator[Path]:
        path = self.save(data, suffix)
        try:
            yield path
        finally:
            self.delete(path)

    def sweep_expired(self, now: float | None = None) -> int:
        now = time.time() if now is None else now
        removed = 0
        for p in self.root.iterdir():
            if p.is_file() and now - p.stat().st_mtime > self.ttl:
                self.delete(p)
                removed += 0 if p.exists() else 1
        return removed

    def count(self) -> int:
        return sum(1 for p in self.root.iterdir() if p.is_file())

    def wipe(self) -> None:
        for p in self.root.iterdir():
            if p.is_file():
                os.remove(p)
