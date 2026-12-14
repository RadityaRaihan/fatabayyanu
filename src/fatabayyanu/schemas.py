"""Skema data (Pydantic) yang dipakai bersama oleh API, bot, dan web."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class MediaType(str, Enum):
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    UNKNOWN = "unknown"


class Verdict(str, Enum):
    """Tiga tingkat verdict + satu status jujur bila tidak ada sinyal.

    Sengaja TIDAK ada nilai "PASTI_HOAKS" atau "PASTI_ASLI" (QS. Al-Hujurat: 6).
    """

    INDIKASI_KUAT = "indikasi_kuat_manipulasi"
    MERAGUKAN = "meragukan_perlu_tabayyun"
    TIDAK_DITEMUKAN = "tidak_ditemukan_indikasi"
    TIDAK_DAPAT_DIANALISIS = "tidak_dapat_dianalisis"


class Evidence(BaseModel):
    """Bukti visual (PNG base64) untuk explainability."""

    title: str
    png_base64: str


class ModuleResult(BaseModel):
    """Keluaran standar setiap modul analisis.

    score: perkiraan probabilitas manipulasi di [0, 1], atau None jika modul
    tidak memberikan sinyal (mis. tidak ada wajah, tidak ada metadata).
    """

    name: str
    available: bool = True
    score: float | None = Field(default=None, ge=0.0, le=1.0)
    weight: float = 1.0
    explanation: str = ""
    details: dict = Field(default_factory=dict)
    evidence: list[Evidence] = Field(default_factory=list)


class FactCheckLink(BaseModel):
    label: str
    url: str


class FactCheckClaim(BaseModel):
    text: str
    claimant: str | None = None
    rating: str | None = None
    publisher: str | None = None
    url: str | None = None


class TabayyunResult(BaseModel):
    verdict: Verdict
    fused_score: float | None
    calibrated_score: float | None
    headline: str
    message: str
    nudge: str
    allow_share: bool
    reasons: list[str]


class AnalysisReport(BaseModel):
    analysis_id: str
    media_type: MediaType
    media_sha256: str
    tabayyun: TabayyunResult
    modules: list[ModuleResult]
    factcheck_links: list[FactCheckLink] = Field(default_factory=list)
    factcheck_claims: list[FactCheckClaim] = Field(default_factory=list)
    processing_ms: int
    disclaimer: str


class ReviewRequest(BaseModel):
    analysis_id: str
    reason: str = Field(default="", max_length=500)


class ReviewTicket(BaseModel):
    ticket_id: str
    analysis_id: str
    status: str
