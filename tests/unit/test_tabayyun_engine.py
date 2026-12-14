"""Bukti dalam kode untuk prinsip tabayyun (QS. Al-Hujurat: 6) dan kaidah al-yaqin la yuzalu bisy-syakk."""

import itertools

import pytest

from fatabayyanu.core.messages_id import BANNED_ABSOLUTE_PHRASES, HEADLINES, MESSAGES, NUDGES
from fatabayyanu.core.tabayyun_engine import (
    TabayyunEngine,
    calibrate,
    decide_verdict,
    fuse_scores,
    share_allowed,
)
from fatabayyanu.schemas import ModuleResult, Verdict


def mr(score, weight=1.0, available=True, **details):
    return ModuleResult(name="m", score=score, weight=weight, available=available, details=details)


def test_fusion_is_weighted_average():
    assert fuse_scores([mr(0.9, 1.0), mr(0.3, 2.0)]) == pytest.approx((0.9 + 0.6) / 3)


def test_fusion_ignores_unavailable_none_and_zero_weight():
    assert fuse_scores([mr(0.9), mr(None), mr(0.1, available=False), mr(0.0, weight=0.0)]) == pytest.approx(0.9)


def test_no_signal_means_cannot_analyze_not_guess():
    res = TabayyunEngine().evaluate([mr(None), mr(0.2, available=False)])
    assert res.verdict == Verdict.TIDAK_DAPAT_DIANALISIS
    assert res.calibrated_score is None


@pytest.mark.parametrize("p,expected", [
    (0.95, Verdict.INDIKASI_KUAT), (0.80, Verdict.INDIKASI_KUAT),
    (0.60, Verdict.MERAGUKAN), (0.35, Verdict.MERAGUKAN),
    (0.10, Verdict.TIDAK_DITEMUKAN),
])
def test_three_level_verdict(p, expected):
    assert decide_verdict(p, 0.35, 0.80) == expected


def test_doubt_does_not_override_presumption_of_authenticity():
    """al-yaqin la yuzalu bisy-syakk: skor ragu-ragu (~0.5-0.7) TIDAK boleh menjadi tuduhan kuat."""
    for p in (0.5, 0.6, 0.7, 0.79):
        assert TabayyunEngine().evaluate([mr(p)]).verdict != Verdict.INDIKASI_KUAT


def test_invalid_thresholds_rejected():
    with pytest.raises(ValueError):
        TabayyunEngine(tau_low=0.8, tau_high=0.5)


def test_temperature_scaling_softens_overconfidence():
    assert calibrate(0.99, 2.0) < 0.99
    assert calibrate(0.5, 3.0) == pytest.approx(0.5)
    assert calibrate(0.7, 1.0) == pytest.approx(0.7)


def test_explicit_ai_declaration_in_metadata_escalates():
    res = TabayyunEngine().evaluate([mr(0.2), mr(0.95, explicit_ai_declaration=True)])
    assert res.verdict == Verdict.INDIKASI_KUAT


def test_share_only_offered_when_no_indication():
    """Anti-namimah: tombol berbagi hanya untuk TIDAK_DITEMUKAN."""
    assert share_allowed(Verdict.TIDAK_DITEMUKAN)
    for v in (Verdict.INDIKASI_KUAT, Verdict.MERAGUKAN, Verdict.TIDAK_DAPAT_DIANALISIS):
        assert not share_allowed(v)


def test_verdict_text_never_absolute():
    """Tidak ada vonis mutlak di headline, pesan, maupun nudge."""
    for text in itertools.chain(HEADLINES.values(), MESSAGES.values(), NUDGES.values()):
        low = text.lower()
        for phrase in BANNED_ABSOLUTE_PHRASES:
            assert phrase not in low, f"frasa vonis mutlak '{phrase}' ditemukan: {text}"


def test_every_verdict_has_reasons_and_nudge():
    for p in (0.05, 0.5, 0.95):
        res = TabayyunEngine().evaluate([mr(p)])
        assert res.reasons and res.nudge and res.message


def test_verdict_enum_has_no_absolute_values():
    names = " ".join(v.value for v in Verdict)
    assert "pasti" not in names and "hoaks" not in names
