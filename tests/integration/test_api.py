"""Uji integrasi endpoint API dengan analyzer stub (tanpa unduh model)."""

from fastapi.testclient import TestClient

from fatabayyanu.api import create_app


def client_for(pipeline, settings):
    return TestClient(create_app(pipeline=pipeline, settings=settings, warmup=False))


def test_health(pipeline_factory, settings):
    with client_for(pipeline_factory(), settings) as c:
        assert c.get("/v1/health").json()["status"] == "ok"


def test_analyze_without_consent_is_rejected(pipeline_factory, settings, jpeg_bytes):
    p = pipeline_factory()
    with client_for(p, settings) as c:
        r = c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)}, data={"consent": "false"})
    assert r.status_code == 403
    assert p.face.calls == 0  # media sama sekali tidak dianalisis


def test_identification_request_is_refused(pipeline_factory, settings, jpeg_bytes):
    p = pipeline_factory()
    with client_for(p, settings) as c:
        r = c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)},
                   data={"consent": "true", "caption": "siapa orang ini?"})
    assert r.status_code == 422
    assert "tajassus" in r.json()["detail"]
    assert p.face.calls == 0  # media tidak dianalisis


def test_analyze_image_high_score(pipeline_factory, settings, jpeg_bytes):
    p = pipeline_factory(face=0.95, synthetic=0.9)
    with client_for(p, settings) as c:
        r = c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)},
                   data={"consent": "true", "user_ref": "42", "caption": "video ustadz"})
    assert r.status_code == 200
    body = r.json()
    assert body["media_type"] == "image"
    assert body["tabayyun"]["verdict"] == "indikasi_kuat_manipulasi"
    assert body["tabayyun"]["allow_share"] is False
    assert body["factcheck_links"]
    rows = p.audit.rows()
    assert len(rows) == 1 and "42" not in rows[0]  # ID asli tidak tersimpan (hanya hash)
    assert p.storage.count() == 0  # tidak ada media tertinggal


def test_analyze_image_low_score_allows_share(pipeline_factory, settings, jpeg_bytes):
    with client_for(pipeline_factory(face=0.05, synthetic=0.1), settings) as c:
        r = c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)}, data={"consent": "true"})
    assert r.json()["tabayyun"]["verdict"] == "tidak_ditemukan_indikasi"
    assert r.json()["tabayyun"]["allow_share"] is True


def test_audio_file_is_deleted_after_analysis(pipeline_factory, settings):
    p = pipeline_factory(audio=0.5)
    with client_for(p, settings) as c:
        r = c.post("/v1/analyze", files={"file": ("vn.ogg", b"OggS" + b"\0" * 200)}, data={"consent": "true"})
    assert r.status_code == 200
    assert r.json()["tabayyun"]["verdict"] == "meragukan_perlu_tabayyun"
    assert p.storage.count() == 0


def test_unsupported_format(pipeline_factory, settings):
    with client_for(pipeline_factory(), settings) as c:
        r = c.post("/v1/analyze", files={"file": ("a.txt", b"hello world")}, data={"consent": "true"})
    assert r.json()["tabayyun"]["verdict"] == "tidak_dapat_dianalisis"


def test_empty_and_oversize(pipeline_factory, settings):
    settings.max_upload_mb = 1
    with client_for(pipeline_factory(), settings) as c:
        assert c.post("/v1/analyze", files={"file": ("a.jpg", b"")}, data={"consent": "true"}).status_code == 400
        big = b"\xff\xd8\xff" + b"0" * (1024 * 1024 + 10)
        assert c.post("/v1/analyze", files={"file": ("a.jpg", big)}, data={"consent": "true"}).status_code == 413


def test_rate_limit(pipeline_factory, settings, jpeg_bytes):
    settings.rate_limit_per_minute = 2
    with client_for(pipeline_factory(), settings) as c:
        codes = [c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)},
                        data={"consent": "true", "user_ref": "u"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_report_and_forget(pipeline_factory, settings, jpeg_bytes):
    with client_for(pipeline_factory(), settings) as c:
        aid = c.post("/v1/analyze", files={"file": ("a.jpg", jpeg_bytes)},
                     data={"consent": "true", "user_ref": "7"}).json()["analysis_id"]
        r = c.post("/v1/report", json={"analysis_id": aid, "reason": "menurut saya asli"})
        assert r.status_code == 200 and r.json()["status"] == "menunggu_tinjauan"
        assert c.post("/v1/report", json={"analysis_id": "tidak-ada"}).status_code == 404
        assert c.post("/v1/forget", data={"user_ref": "7"}).json()["anonymized_records"] == 1
