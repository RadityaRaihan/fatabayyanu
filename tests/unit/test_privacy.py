"""Bukti dalam kode untuk Hifz al-'Irdh & amanah data (QS. An-Nisa: 58, QS. Al-Hujurat: 12)."""

import os
import time

import pytest

from fatabayyanu.persistence import AuditLog
from fatabayyanu.privacy.guards import (
    ConsentRequiredError,
    RateLimiter,
    anonymize_user,
    is_identification_request,
    require_consent,
)
from fatabayyanu.privacy.ttl_storage import TTLMediaStorage


def test_media_deleted_right_after_analysis(tmp_path):
    st = TTLMediaStorage(tmp_path, ttl_seconds=600)
    with st.hold(b"data", ".jpg") as p:
        assert p.exists()
    assert not p.exists() and st.count() == 0


def test_media_deleted_even_when_analysis_crashes(tmp_path):
    st = TTLMediaStorage(tmp_path)
    with pytest.raises(RuntimeError), st.hold(b"data") as p:
        raise RuntimeError("model crash")
    assert not p.exists()


def test_media_deleted_after_ttl(tmp_path):
    st = TTLMediaStorage(tmp_path, ttl_seconds=10)
    p = st.save(b"tertinggal")
    old = time.time() - 60
    os.utime(p, (old, old))
    assert st.sweep_expired() == 1
    assert not p.exists()


def test_fresh_media_not_swept(tmp_path):
    st = TTLMediaStorage(tmp_path, ttl_seconds=600)
    st.save(b"baru")
    assert st.sweep_expired() == 0


def test_stored_filename_is_random_not_original(tmp_path):
    p = TTLMediaStorage(tmp_path).save(b"x", ".jpg")
    assert len(p.stem) == 32 and p.suffix == ".jpg"


def test_unsafe_suffix_dropped(tmp_path):
    p = TTLMediaStorage(tmp_path).save(b"x", "/../../evil.sh")
    assert p.parent == tmp_path and p.suffix == ""


def test_consent_required():
    with pytest.raises(ConsentRequiredError):
        require_consent(False)
    require_consent(True)


def test_user_id_is_hashed_and_stable():
    h = anonymize_user("123456789", "s")
    assert h == anonymize_user("123456789", "s")
    assert "123456789" not in h
    assert h != anonymize_user("123456789", "secret-lain")
    assert anonymize_user(None, "s") is None


@pytest.mark.parametrize("text", [
    "siapa orang ini?", "Siapa dia sebenarnya", "tolong identifikasi wajah ini",
    "cari akun orang ini", "who is this", "kenali suara ini siapa",
])
def test_identification_requests_detected(text):
    assert is_identification_request(text)


@pytest.mark.parametrize("text", ["apakah video ini asli?", "cek foto ini dong", "ini hoaks bukan"])
def test_normal_requests_not_flagged(text):
    assert not is_identification_request(text)


def test_rate_limiter():
    rl = RateLimiter(2)
    assert rl.allow("u", 0) and rl.allow("u", 1)
    assert not rl.allow("u", 2)
    assert rl.allow("u", 62)
    assert rl.allow("other", 2)


def test_audit_log_never_stores_raw_user_id():
    log = AuditLog(":memory:")
    uh = anonymize_user("987654321", "s")
    log.record(analysis_id="a1", channel="telegram", user_hash=uh, media_type="image", media_sha256="f" * 64,
               fused=0.5, calibrated=0.5, verdict="x", models="m", processing_ms=1)
    dump = repr(log.rows())
    assert "987654321" not in dump
    assert log.delete_user(uh) == 1
    assert uh not in repr(log.rows())


def test_review_ticket():
    log = AuditLog(":memory:")
    log.record(analysis_id="a1", channel=None, user_hash=None, media_type="image", media_sha256="0",
               fused=None, calibrated=None, verdict="x", models="m", processing_ms=1)
    assert log.exists("a1") and not log.exists("zzz")
    t = log.create_ticket("a1", "salah deteksi")
    assert len(t) == 12 and len(log.rows("review_ticket")) == 1
