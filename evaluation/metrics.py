"""Metrik evaluasi: klasifikasi, EER, ECE, dan metrik khas tabayyun (tingkat salah tuduh)."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)


def eer(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Equal Error Rate: titik di mana FPR = FNR (metrik standar ASVspoof)."""
    fpr, tpr, _ = roc_curve(y_true, y_score)
    fnr = 1 - tpr
    i = int(np.nanargmin(np.abs(fnr - fpr)))
    return float((fpr[i] + fnr[i]) / 2)


def ece(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10) -> float:
    """Expected Calibration Error: selisih rata-rata keyakinan vs akurasi per bin."""
    bins = np.linspace(0, 1, n_bins + 1)
    total = 0.0
    for lo, hi in zip(bins[:-1], bins[1:], strict=True):
        mask = (y_prob > lo) & (y_prob <= hi) if lo > 0 else (y_prob >= lo) & (y_prob <= hi)
        if mask.any():
            total += mask.mean() * abs(y_prob[mask].mean() - y_true[mask].mean())
    return float(total)


def binary_metrics(y_true: np.ndarray, y_prob: np.ndarray, threshold: float) -> dict:
    y_pred = (y_prob >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    out = {
        "threshold": threshold,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "fpr": fp / (fp + tn) if (fp + tn) else 0.0,
        "fnr": fn / (fn + tp) if (fn + tp) else 0.0,
        "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn),
    }
    return {k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in out.items()}


def tabayyun_metrics(y_true: np.ndarray, y_prob: np.ndarray, tau_low: float, tau_high: float) -> dict:
    """Distribusi tiga tingkat verdict per kelas.

    false_accusation_rate = proporsi media ASLI yang diberi verdict INDIKASI_KUAT
    (metrik paling penting dari sisi etika: potensi fitnah oleh sistem).
    """
    red = y_prob >= tau_high
    yellow = (y_prob >= tau_low) & ~red
    green = y_prob < tau_low
    real, fake = y_true == 0, y_true == 1

    def frac(mask, cls):
        return round(float(mask[cls].mean()), 4) if cls.any() else None

    return {
        "real_red_false_accusation_rate": frac(red, real),
        "real_yellow_rate": frac(yellow, real),
        "real_green_rate": frac(green, real),
        "fake_red_rate": frac(red, fake),
        "fake_yellow_rate": frac(yellow, fake),
        "fake_green_missed_rate": frac(green, fake),
    }


def full_report(y_true, y_prob, tau_low: float, tau_high: float) -> dict:
    y_true = np.asarray(y_true, dtype=int)
    y_prob = np.asarray(y_prob, dtype=float)
    both = len(np.unique(y_true)) == 2
    return {
        "n": int(len(y_true)),
        "n_real": int((y_true == 0).sum()),
        "n_fake": int((y_true == 1).sum()),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4) if both else None,
        "eer": round(eer(y_true, y_prob), 4) if both else None,
        "ece": round(ece(y_true, y_prob), 4),
        "at_0.5": binary_metrics(y_true, y_prob, 0.5),
        "at_tau_high": binary_metrics(y_true, y_prob, tau_high),
        "tabayyun_levels": tabayyun_metrics(y_true, y_prob, tau_low, tau_high),
    }
