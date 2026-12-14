"""Audit bias: bandingkan tingkat salah tuduh (FPR) & tingkat lolos (FNR) antar subgrup.

subgroups.csv: kolom `file` (nama file) dan `subgroup` (mis. "kulit_gelap", "perempuan", "aksen_jawa").
Prinsip Al-'Adl: sistem tidak boleh lebih sering menuduh kelompok tertentu.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def audit(scored: pd.DataFrame, subgroups: pd.DataFrame, threshold: float) -> dict:
    df = scored.copy()
    df["name"] = df["file"].map(lambda f: Path(f).name)
    df = df.merge(subgroups.rename(columns={"file": "name"}), on="name", how="inner")
    if df.empty:
        return {"note": "tidak ada file yang cocok dengan subgroups.csv"}
    df["pred"] = (df["prob"] >= threshold).astype(int)
    groups = {}
    for g, sub in df.groupby("subgroup"):
        real, fake = sub[sub["label"] == 0], sub[sub["label"] == 1]
        groups[str(g)] = {
            "n": int(len(sub)),
            "fpr_false_accusation": round(float(real["pred"].mean()), 4) if len(real) else None,
            "fnr_missed": round(float(1 - fake["pred"].mean()), 4) if len(fake) else None,
        }
    fprs = [v["fpr_false_accusation"] for v in groups.values() if v["fpr_false_accusation"] is not None]
    fnrs = [v["fnr_missed"] for v in groups.values() if v["fnr_missed"] is not None]
    return {
        "threshold": threshold,
        "groups": groups,
        "max_fpr_gap": round(max(fprs) - min(fprs), 4) if len(fprs) > 1 else None,
        "max_fnr_gap": round(max(fnrs) - min(fnrs), 4) if len(fnrs) > 1 else None,
    }
