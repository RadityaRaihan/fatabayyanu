"""Evaluasi Fatabayyanu pada dataset berlabel.

Struktur data yang diharapkan:
    data/eval/<split>/<modality>/real/*.{jpg,png,ogg,wav,mp4,...}
    data/eval/<split>/<modality>/fake/*
    data/eval/<split>/subgroups.csv   (opsional: kolom file,subgroup untuk audit bias)

<split>    = val | test        (kalibrasi di val, laporan akhir di test)
<modality> = image | audio | video

Contoh:
    python evaluation/evaluate.py --split test --modality image
    python evaluation/evaluate.py --split test --modality image --robustness whatsapp

Seluruh angka di laporan WAJIB berasal dari keluaran skrip ini (evaluation/results/).
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "evaluation"))

from metrics import full_report  # noqa: E402

from fatabayyanu.analyzers.audio import ffmpeg_exe  # noqa: E402
from fatabayyanu.config import get_settings  # noqa: E402
from fatabayyanu.core.pipeline import AnalysisPipeline  # noqa: E402
from fatabayyanu.core.tabayyun_engine import calibrate  # noqa: E402
from fatabayyanu.persistence import AuditLog  # noqa: E402

EXTS = {
    "image": {".jpg", ".jpeg", ".png", ".webp", ".bmp"},
    "audio": {".wav", ".ogg", ".opus", ".mp3", ".flac", ".m4a"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
}


def whatsapp_image(data: bytes) -> bytes:
    """Simulasi kompresi WhatsApp: resize sisi terpanjang 1600 px + JPEG kualitas ~60, EXIF dibuang."""
    from PIL import Image

    img = Image.open(io.BytesIO(data)).convert("RGB")
    img.thumbnail((1600, 1600))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=60)
    return buf.getvalue()


def whatsapp_audio(path: Path) -> bytes:
    """Simulasi voice note WhatsApp: Opus 16 kbps mono 16 kHz."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "vn.ogg"
        subprocess.run([ffmpeg_exe(), "-loglevel", "error", "-y", "-i", str(path), "-ac", "1", "-ar", "16000",
                        "-c:a", "libopus", "-b:a", "16k", str(out)], check=True)
        return out.read_bytes()


def collect(split: str, modality: str) -> list[tuple[Path, int]]:
    base = ROOT / "data" / "eval" / split / modality
    items = []
    for label_name, y in (("real", 0), ("fake", 1)):
        folder = base / label_name
        if folder.exists():
            items += [(p, y) for p in sorted(folder.rglob("*")) if p.suffix.lower() in EXTS[modality]]
    if not items:
        raise SystemExit(f"Tidak ada data di {base}/(real|fake)/")
    return items


def run(split: str, modality: str, robustness: str | None, limit: int | None) -> None:
    settings = get_settings()
    pipe = AnalysisPipeline(settings, audit=AuditLog(":memory:"))
    print("Status model:", pipe.warmup())
    items = collect(split, modality)
    if limit:
        rng = np.random.default_rng(42)
        idx = rng.permutation(len(items))[:limit]
        items = [items[i] for i in sorted(idx)]

    rows = []
    for i, (path, y) in enumerate(items, 1):
        data = path.read_bytes()
        if robustness == "whatsapp":
            data = whatsapp_image(data) if modality == "image" else whatsapp_audio(path) if modality == "audio" \
                else data
        t0 = time.perf_counter()
        rep = pipe.analyze(data, consent=True, filename=path.name, channel="eval")
        latency = (time.perf_counter() - t0) * 1000
        row = {"file": str(path.relative_to(ROOT)), "label": y, "fused": rep.tabayyun.fused_score,
               "calibrated": rep.tabayyun.calibrated_score, "verdict": rep.tabayyun.verdict.value,
               "latency_ms": round(latency, 1)}
        for m in rep.modules:
            row[f"score::{m.name}"] = m.score
        rows.append(row)
        if i % 25 == 0 or i == len(items):
            print(f"[{i}/{len(items)}] {path.name} -> {row['verdict']} ({row['calibrated']})")

    df = pd.DataFrame(rows)
    tag = f"{split}_{modality}" + (f"_{robustness}" if robustness else "")
    out_dir = ROOT / "evaluation" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / f"predictions_{tag}.csv", index=False)

    scored = df.dropna(subset=["fused"]).copy()
    scored["prob"] = [calibrate(s, settings.temperature) for s in scored["fused"]]
    report = {
        "split": split, "modality": modality, "robustness": robustness,
        "models": pipe.model_ids(), "temperature": settings.temperature,
        "tau_low": settings.tau_low, "tau_high": settings.tau_high,
        "n_total": len(df), "n_not_analyzable": int(df["fused"].isna().sum()),
        "latency_ms_mean": round(float(df["latency_ms"].mean()), 1),
        "latency_ms_p95": round(float(df["latency_ms"].quantile(0.95)), 1),
        "fused": full_report(scored["label"], scored["prob"], settings.tau_low, settings.tau_high),
        "per_module": {},
    }
    for col in [c for c in df.columns if c.startswith("score::")]:
        sub = df.dropna(subset=[col])
        if len(sub) and sub["label"].nunique() == 2:
            report["per_module"][col[7:]] = full_report(sub["label"], sub[col], settings.tau_low, settings.tau_high)

    sg_file = ROOT / "data" / "eval" / split / "subgroups.csv"
    if sg_file.exists():
        from bias_audit import audit

        report["bias_audit"] = audit(scored, pd.read_csv(sg_file), settings.tau_high)

    (out_dir / f"metrics_{tag}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    plot(scored, settings, out_dir, tag)
    print(json.dumps(report["fused"], indent=2))
    print(f"\nHasil tersimpan di {out_dir}")


def plot(scored: pd.DataFrame, settings, out_dir: Path, tag: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

    if scored["label"].nunique() == 2:
        fig, ax = plt.subplots(figsize=(5, 5))
        RocCurveDisplay.from_predictions(scored["label"], scored["prob"], ax=ax, name="Fatabayyanu (fusi)")
        ax.plot([0, 1], [0, 1], "k--", lw=0.8)
        ax.set_title(f"ROC — {tag}")
        fig.savefig(out_dir / f"roc_{tag}.png", dpi=150, bbox_inches="tight")
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(5, 4))
    ConfusionMatrixDisplay.from_predictions(
        scored["label"], (scored["prob"] >= settings.tau_high).astype(int),
        display_labels=["Asli", "Manipulasi"], ax=ax, colorbar=False)
    ax.set_title(f"Confusion matrix @τ_high={settings.tau_high:.2f}")
    fig.savefig(out_dir / f"confusion_{tag}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    for y, name, color in ((0, "Asli", "#16a34a"), (1, "Manipulasi", "#dc2626")):
        ax.hist(scored.loc[scored["label"] == y, "prob"], bins=20, range=(0, 1), alpha=0.6, label=name, color=color)
    for t in (settings.tau_low, settings.tau_high):
        ax.axvline(t, color="k", ls="--", lw=1)
    ax.set_xlabel("Skor terkalibrasi")
    ax.set_ylabel("Jumlah")
    ax.legend()
    ax.set_title("Distribusi skor & ambang tiga tingkat")
    fig.savefig(out_dir / f"hist_{tag}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["val", "test"])
    ap.add_argument("--modality", required=True, choices=["image", "audio", "video"])
    ap.add_argument("--robustness", choices=["whatsapp"], default=None)
    ap.add_argument("--limit", type=int, default=None, help="ambil sampel acak N file (seed 42)")
    a = ap.parse_args()
    run(a.split, a.modality, a.robustness, a.limit)
