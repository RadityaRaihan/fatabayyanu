"""Orkestrasi analisis: media -> modul-modul -> Tabayyun Engine -> laporan + audit log."""

from __future__ import annotations

import logging
import time
import uuid

from fatabayyanu.analyzers.audio import AudioSpoofAnalyzer
from fatabayyanu.analyzers.factcheck import build_links, search_claims
from fatabayyanu.analyzers.image import ELAAnalyzer, FaceDeepfakeAnalyzer, SyntheticImageAnalyzer, load_image
from fatabayyanu.analyzers.metadata import MetadataAnalyzer, sha256_hex
from fatabayyanu.analyzers.video import VideoFrameAnalyzer
from fatabayyanu.config import Settings
from fatabayyanu.core.media_router import detect_media_type, suffix_for
from fatabayyanu.core.messages_id import DISCLAIMER
from fatabayyanu.core.tabayyun_engine import TabayyunEngine
from fatabayyanu.persistence import AuditLog
from fatabayyanu.privacy.guards import anonymize_user, require_consent
from fatabayyanu.privacy.ttl_storage import TTLMediaStorage
from fatabayyanu.schemas import AnalysisReport, MediaType, ModuleResult

logger = logging.getLogger(__name__)


class AnalysisPipeline:
    def __init__(self, settings: Settings, audit: AuditLog | None = None, storage: TTLMediaStorage | None = None,
                 face=None, synthetic=None, ela=None, audio=None, metadata=None, video=None):
        s = settings
        self.settings = s
        self.engine = TabayyunEngine(s.tau_low, s.tau_high, s.temperature)
        self.audit = audit or AuditLog(s.audit_db_path)
        self.storage = storage or TTLMediaStorage(s.temp_dir, s.media_ttl_seconds)
        self.face = face or FaceDeepfakeAnalyzer(s.face_model_id, s.device, s.weight_face)
        self.synthetic = synthetic or SyntheticImageAnalyzer(s.synthetic_model_id, s.device, s.weight_synthetic)
        self.ela = ela or ELAAnalyzer(s.weight_ela)
        self.audio = audio or AudioSpoofAnalyzer(s.audio_model_id, s.device, s.weight_audio, s.max_audio_seconds)
        self.metadata = metadata or MetadataAnalyzer(s.weight_metadata)
        self.video = video or VideoFrameAnalyzer(self.face, s.video_frames)

    # ------------------------------------------------------------------ modul per jenis media
    def _image_modules(self, data: bytes) -> list[ModuleResult]:
        try:
            img = load_image(data)
        except Exception as exc:
            return [ModuleResult(name="Pembaca Citra", available=False, explanation=f"citra rusak: {exc}")]
        return [self.face.analyze(img), self.synthetic.analyze(img), self.ela.analyze(img),
                self.metadata.analyze(data, img)]

    def _audio_modules(self, data: bytes, suffix: str) -> list[ModuleResult]:
        with self.storage.hold(data, suffix) as path:
            return [self.audio.analyze(path), self.metadata.analyze(data)]

    def _video_modules(self, data: bytes, suffix: str) -> list[ModuleResult]:
        with self.storage.hold(data, suffix) as path:
            return [self.video.analyze(path), self.audio.analyze(path), self.metadata.analyze(data)]

    def model_ids(self) -> str:
        s = self.settings
        return f"face={s.face_model_id};synthetic={s.synthetic_model_id};audio={s.audio_model_id}"

    # ------------------------------------------------------------------ API utama
    def analyze(self, data: bytes, *, consent: bool, filename: str | None = None, content_type: str | None = None,
                caption: str | None = None, channel: str = "api", user_ref: str | None = None) -> AnalysisReport:
        require_consent(consent)
        t0 = time.perf_counter()
        media_type = detect_media_type(data, filename, content_type)
        suffix = suffix_for(media_type, filename)

        if media_type == MediaType.IMAGE:
            modules = self._image_modules(data)
        elif media_type == MediaType.AUDIO:
            modules = self._audio_modules(data, suffix)
        elif media_type == MediaType.VIDEO:
            modules = self._video_modules(data, suffix)
        else:
            modules = [ModuleResult(name="Media Router", available=False, explanation="format media tidak didukung")]

        tabayyun = self.engine.evaluate(modules)
        analysis_id = uuid.uuid4().hex
        elapsed = int((time.perf_counter() - t0) * 1000)
        digest = sha256_hex(data)

        self.audit.record(
            analysis_id=analysis_id, channel=channel,
            user_hash=anonymize_user(user_ref, self.settings.user_hash_secret),
            media_type=media_type.value, media_sha256=digest, fused=tabayyun.fused_score,
            calibrated=tabayyun.calibrated_score, verdict=tabayyun.verdict.value,
            models=self.model_ids(), processing_ms=elapsed,
        )
        return AnalysisReport(
            analysis_id=analysis_id, media_type=media_type, media_sha256=digest, tabayyun=tabayyun,
            modules=modules, factcheck_links=build_links(media_type, caption),
            factcheck_claims=search_claims(caption or "", self.settings.google_factcheck_api_key),
            processing_ms=elapsed, disclaimer=DISCLAIMER,
        )

    def warmup(self) -> dict[str, str]:
        """Muat semua model di awal agar permintaan pertama tidak lambat."""
        status = {}
        for name, lazy in (("face", self.face.pipe), ("synthetic", self.synthetic.pipe), ("audio", self.audio.pipe)):
            status[name] = "ok" if lazy.get() is not None else f"error: {lazy.error}"
        return status
