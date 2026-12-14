"""Kalibrasi Tabayyun Engine pada split VALIDASI (bukan test, agar tidak bocor).

1. Temperature T  : minimalkan negative log-likelihood atas logit(skor fusi).
2. τ_high         : minimalkan biaya C(τ) = c_FP·FP(τ) + c_FN·FN(τ), dengan c_FP > c_FN
                    (salah menuduh media asli lebih berat daripada meloloskan; kaidah
                    dar'ul mafasid muqaddam 'ala jalbil mashalih & larangan menuduh tanpa bukti).
3. τ_low          : ambang tertinggi yang masih menangkap ≥ target_recall media manipulasi
                    ke dalam zona kuning/merah, dibatasi < τ_high.

    python evaluation/calibrate.py --predictions evaluation/results/predictions_val_image.csv
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

EPS = 1e-6


def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def fit_temperature(scores: np.ndarray, y: np.ndarray) -> float:
    z = logit(scores)

    def nll(t):
        p = np.clip(1 / (1 + np.exp(-z / t)), EPS, 1 - EPS)
        return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

    return float(minimize_scalar(nll, bounds=(0.05, 20), method="bounded").x)


def pick_tau_high(p: np.ndarray, y: np.ndarray, c_fp: float, c_fn: float) -> float:
    grid = np.linspace(0.5, 0.99, 50)
    costs = [c_fp * np.sum((p >= t) & (y == 0)) + c_fn * np.sum((p < t) & (y == 1)) for t in grid]
    return float(grid[int(np.argmin(costs))])


def pick_tau_low(p: np.ndarray, y: np.ndarray, tau_high: float, target_recall: float) -> float:
    fake = np.sort(p[y == 1])
    if len(fake) == 0:
        return min(0.35, tau_high - 0.05)
    tau = float(np.quantile(fake, 1 - target_recall))
    return float(np.clip(tau, 0.05, tau_high - 0.05))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--c-fp", type=float, default=3.0)
    ap.add_argument("--c-fn", type=float, default=1.0)
    ap.add_argument("--target-recall", type=float, default=0.90)
    ap.add_argument("--out", default="evaluation/results/calibration.json")
    a = ap.parse_args()

    df = pd.read_csv(a.predictions).dropna(subset=["fused"])
    if "_val_" not in Path(a.predictions).name:
        print("PERINGATAN: kalibrasi sebaiknya memakai split validasi, bukan test.")
    s, y = df["fused"].to_numpy(float), df["label"].to_numpy(int)
    t = fit_temperature(s, y)
    p = 1 / (1 + np.exp(-logit(s) / t))
    tau_high = pick_tau_high(p, y, a.c_fp, a.c_fn)
    tau_low = pick_tau_low(p, y, tau_high, a.target_recall)
    out = {"temperature": round(t, 4), "tau_low": round(tau_low, 4), "tau_high": round(tau_high, 4),
           "c_fp": a.c_fp, "c_fn": a.c_fn, "target_recall": a.target_recall, "n": int(len(df)),
           "source": a.predictions}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
