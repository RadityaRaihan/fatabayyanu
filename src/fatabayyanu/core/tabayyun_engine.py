"""TABAYYUN ENGINE — inti pengambilan keputusan Fatabayyanu.

Alur:
    1. Fusi skor berbobot dari modul yang memberi sinyal  : s = Σ w_i s_i / Σ w_i
    2. Kalibrasi temperature scaling                      : p = σ(logit(s) / T)
    3. Dua ambang batas cost-sensitive -> tiga tingkat verdict
           p ≥ τ_high          -> INDIKASI_KUAT
           τ_low ≤ p < τ_high  -> MERAGUKAN
           p < τ_low           -> TIDAK_DITEMUKAN
    4. Tidak ada sinyal sama sekali -> TIDAK_DAPAT_DIANALISIS (tidak menebak)

Pemetaan prinsip syariah ke kode (lihat ETHICS.md):
    * QS. Al-Hujurat: 6 (tabayyun)        -> verdict berlapis, tidak ada vonis mutlak
    * Kaidah al-yaqin la yuzalu bisy-syakk -> τ_high tinggi; keraguan tidak mengalahkan
                                             praduga asal (konten dianggap asli sampai ada bukti kuat)
    * Larangan namimah                    -> allow_share=False untuk verdict selain TIDAK_DITEMUKAN
    * QS. Al-Isra: 36                     -> reasons (explainability) wajib diisi
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from fatabayyanu.core.messages_id import HEADLINES, MESSAGES, NUDGES
from fatabayyanu.schemas import ModuleResult, TabayyunResult, Verdict

_EPS = 1e-6


def logit(p: float) -> float:
    p = min(max(p, _EPS), 1 - _EPS)
    return math.log(p / (1 - p))


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))


def calibrate(score: float, temperature: float) -> float:
    """Temperature scaling (Guo et al., 2017). T > 1 melunakkan keyakinan berlebih."""
    if temperature <= 0:
        raise ValueError("temperature harus > 0")
    return sigmoid(logit(score) / temperature)


def fuse_scores(results: Sequence[ModuleResult]) -> float | None:
    """Rata-rata berbobot dari modul yang tersedia dan memberi skor."""
    usable = [r for r in results if r.available and r.score is not None and r.weight > 0]
    if not usable:
        return None
    total_w = sum(r.weight for r in usable)
    return sum(r.weight * r.score for r in usable) / total_w  # type: ignore[operator]


def decide_verdict(p: float | None, tau_low: float, tau_high: float) -> Verdict:
    if not 0.0 <= tau_low < tau_high <= 1.0:
        raise ValueError("harus berlaku 0 ≤ tau_low < tau_high ≤ 1")
    if p is None:
        return Verdict.TIDAK_DAPAT_DIANALISIS
    if p >= tau_high:
        return Verdict.INDIKASI_KUAT
    if p >= tau_low:
        return Verdict.MERAGUKAN
    return Verdict.TIDAK_DITEMUKAN


def share_allowed(verdict: Verdict) -> bool:
    """Anti-namimah: bot hanya menawarkan berbagi bila tidak ada indikasi manipulasi."""
    return verdict == Verdict.TIDAK_DITEMUKAN


def build_reasons(results: Sequence[ModuleResult]) -> list[str]:
    reasons: list[str] = []
    for r in results:
        if not r.available:
            reasons.append(f"[{r.name}] tidak dijalankan: {r.explanation}")
        elif r.score is None:
            reasons.append(f"[{r.name}] tidak memberi sinyal: {r.explanation}")
        else:
            reasons.append(f"[{r.name}] skor {r.score:.2f} — {r.explanation}")
    return reasons


class TabayyunEngine:
    def __init__(self, tau_low: float = 0.35, tau_high: float = 0.80, temperature: float = 1.0):
        decide_verdict(0.5, tau_low, tau_high)  # validasi parameter sejak awal
        self.tau_low = tau_low
        self.tau_high = tau_high
        self.temperature = temperature

    def evaluate(self, results: Sequence[ModuleResult]) -> TabayyunResult:
        fused = fuse_scores(results)
        calibrated = None if fused is None else calibrate(fused, self.temperature)

        # Bukti eksplisit (mis. metadata/C2PA menyatakan dibuat oleh AI generatif)
        # cukup untuk menaikkan status ke INDIKASI_KUAT: ini bukti, bukan dugaan.
        explicit = any(r.details.get("explicit_ai_declaration") for r in results)

        verdict = decide_verdict(calibrated, self.tau_low, self.tau_high)
        if explicit and verdict != Verdict.INDIKASI_KUAT:
            verdict = Verdict.INDIKASI_KUAT
            if calibrated is None:
                calibrated = fused = 1.0

        return TabayyunResult(
            verdict=verdict,
            fused_score=None if fused is None else round(fused, 4),
            calibrated_score=None if calibrated is None else round(calibrated, 4),
            headline=HEADLINES[verdict],
            message=MESSAGES[verdict],
            nudge=NUDGES[verdict],
            allow_share=share_allowed(verdict),
            reasons=build_reasons(results),
        )
