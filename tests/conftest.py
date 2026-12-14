"""Fixture bersama. Analyzer berbasis model diganti stub agar test cepat & tidak butuh internet/GPU."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from fatabayyanu.config import Settings
from fatabayyanu.core.pipeline import AnalysisPipeline
from fatabayyanu.persistence import AuditLog
from fatabayyanu.privacy.ttl_storage import TTLMediaStorage
from fatabayyanu.schemas import ModuleResult


class StubAnalyzer:
    def __init__(self, name: str, score: float | None, weight: float = 1.0):
        self.name, self.score, self.weight = name, score, weight
        self.calls = 0

    def analyze(self, *args, **kwargs) -> ModuleResult:
        self.calls += 1
        return ModuleResult(name=self.name, score=self.score, weight=self.weight, explanation="stub")


class StubPipe:
    model_id = "stub"
    error = None

    def get(self):
        return object()


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(temp_dir=str(tmp_path / "media"), audit_db_path=":memory:", calibration_file="tidak-ada.json",
                    user_hash_secret="rahasia-test", rate_limit_per_minute=100)  # noqa: S106


@pytest.fixture
def jpeg_bytes() -> bytes:
    rng = np.random.default_rng(0)
    img = Image.fromarray(rng.integers(0, 255, (128, 128, 3), dtype=np.uint8))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    return buf.getvalue()


def make_pipeline(settings: Settings, face: float | None = 0.9, synthetic: float | None = 0.9,
                  audio: float | None = 0.9) -> AnalysisPipeline:
    face_stub = StubAnalyzer("face", face)
    face_stub.pipe = StubPipe()
    synth_stub = StubAnalyzer("synthetic", synthetic)
    synth_stub.pipe = StubPipe()
    audio_stub = StubAnalyzer("audio", audio)
    audio_stub.pipe = StubPipe()
    return AnalysisPipeline(
        settings, audit=AuditLog(":memory:"), storage=TTLMediaStorage(settings.temp_dir, settings.media_ttl_seconds),
        face=face_stub, synthetic=synth_stub, audio=audio_stub, video=StubAnalyzer("video", face),
    )


@pytest.fixture
def pipeline_factory(settings):
    return lambda **kw: make_pipeline(settings, **kw)
