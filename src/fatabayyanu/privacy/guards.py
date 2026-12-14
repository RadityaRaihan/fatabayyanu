"""Penjaga etika di sisi masukan: persetujuan, anonimisasi, penolakan identifikasi, rate limit."""

from __future__ import annotations

import hashlib
import hmac
import re
import threading
import time
from collections import defaultdict, deque


class ConsentRequiredError(PermissionError):
    """Dilempar bila media dikirim tanpa persetujuan kebijakan privasi."""


def require_consent(consent: bool) -> None:
    if not consent:
        raise ConsentRequiredError(
            "Persetujuan kebijakan privasi diperlukan sebelum media dianalisis."
        )


def anonymize_user(user_ref: str | None, secret: str) -> str | None:
    """HMAC-SHA256 atas ID pengguna: log tidak pernah menyimpan ID asli."""
    if not user_ref:
        return None
    return hmac.new(secret.encode(), str(user_ref).encode(), hashlib.sha256).hexdigest()[:24]


_IDENTIFY_PATTERNS = [
    r"\bsiapa\s+(orang|dia|ini|itu|yang|wanita|pria|cewek|cowok|perempuan|laki)",
    r"\b(kenal|kenali|identifikasi|identitas)\b.*\b(orang|wajah|dia|ini|suara)",
    r"\b(cari|lacak|temukan)\b.*\b(akun|alamat|nama|rumah|nomor)\b",
    r"\bwho\s+is\s+(this|that|he|she)\b",
    r"\bnama\s+(orang|dia)\b",
]


def is_identification_request(text: str) -> bool:
    """Deteksi permintaan identifikasi orang (tajassus) agar ditolak secara santun."""
    low = (text or "").lower()
    return any(re.search(p, low) for p in _IDENTIFY_PATTERNS)


class RateLimiter:
    """Sliding window sederhana per pengguna (mencegah penyalahgunaan & uji coba adversarial massal)."""

    def __init__(self, max_per_minute: int):
        self.max = max_per_minute
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        with self._lock:
            q = self._hits[key]
            while q and now - q[0] > 60:
                q.popleft()
            if len(q) >= self.max:
                return False
            q.append(now)
            return True
