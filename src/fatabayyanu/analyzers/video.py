"""Analisis video = sampling frame (detektor wajah deepfake) + trek audio (detektor suara)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from fatabayyanu.analyzers.base import png_base64
from fatabayyanu.analyzers.image import FaceDeepfakeAnalyzer
from fatabayyanu.schemas import Evidence, ModuleResult


def sample_frames(path: str | Path, n: int = 12) -> list[Image.Image]:
    import cv2

    cap = cv2.VideoCapture(str(path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        cap.release()
        raise ValueError("video tidak dapat dibaca")
    idxs = np.linspace(0, total - 1, num=min(n, total), dtype=int)
    frames: list[Image.Image] = []
    for i in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, frame = cap.read()
        if ok:
            frames.append(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
    cap.release()
    return frames


def top_k_mean(scores: list[float], k: int = 3) -> float:
    """Manipulasi sering hanya pada sebagian frame, jadi dipakai rata-rata k frame tertinggi."""
    return float(np.mean(sorted(scores, reverse=True)[:k]))


def timeline_png(scores: list[float | None]) -> str:
    img = Image.new("RGB", (40 * len(scores) + 20, 120), "white")
    d = ImageDraw.Draw(img)
    for i, s in enumerate(scores):
        x = 10 + i * 40
        if s is None:
            d.rectangle([x, 90, x + 30, 100], fill=(200, 200, 200))
            continue
        h = int(80 * s)
        d.rectangle([x, 100 - h, x + 30, 100], fill=(220, 38, 38) if s >= 0.5 else (22, 163, 74))
        d.text((x, 104), f"{s:.2f}", fill=(0, 0, 0))
    return png_base64(img)


class VideoFrameAnalyzer:
    name = "Detektor Wajah Deepfake (frame video)"

    def __init__(self, face: FaceDeepfakeAnalyzer, n_frames: int = 12):
        self.face = face
        self.n_frames = n_frames

    def analyze(self, path: str | Path) -> ModuleResult:
        w = self.face.weight
        try:
            frames = sample_frames(path, self.n_frames)
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=w, explanation=str(exc))
        per_frame: list[float | None] = []
        try:
            for fr in frames:
                scores, _ = self.face.score_faces(fr)
                per_frame.append(max(scores) if scores else None)
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=w, explanation=str(exc))
        valid = [s for s in per_frame if s is not None]
        if not valid:
            return ModuleResult(name=self.name, weight=w, score=None,
                                explanation=f"tidak ada wajah pada {len(frames)} frame sampel")
        score = top_k_mean(valid)
        return ModuleResult(
            name=self.name, weight=w, score=round(score, 4),
            explanation=f"wajah ditemukan di {len(valid)}/{len(frames)} frame; rata-rata 3 frame tertinggi",
            details={"frame_scores": [None if s is None else round(s, 4) for s in per_frame]},
            evidence=[Evidence(title="Skor per frame (abu-abu = tanpa wajah)", png_base64=timeline_png(per_frame))],
        )
