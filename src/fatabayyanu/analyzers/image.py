"""Analisis citra: deteksi wajah deepfake, deteksi gambar buatan AI, dan Error Level Analysis.

Catatan etika: deteksi wajah di sini HANYA untuk memotong (crop) area wajah agar
classifier fokus. Tidak ada pengenalan identitas (face recognition) — QS. Al-Hujurat: 12.
"""

from __future__ import annotations

import io

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from fatabayyanu.analyzers.base import LazyHFPipeline, fake_probability, png_base64
from fatabayyanu.schemas import Evidence, ModuleResult


def load_image(data: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(data))
    img.load()
    return img.convert("RGB")


def detect_faces(img: Image.Image, min_size: int = 48) -> list[tuple[int, int, int, int]]:
    """Kotak wajah (x, y, w, h) dengan Haar cascade OpenCV. Tidak mengenali identitas."""
    import cv2

    gray = cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(min_size, min_size))
    boxes = [tuple(int(v) for v in f) for f in faces]
    boxes.sort(key=lambda b: b[2] * b[3], reverse=True)
    return boxes[:5]


def crop_face(img: Image.Image, box: tuple[int, int, int, int], margin: float = 0.25) -> Image.Image:
    x, y, w, h = box
    mx, my = int(w * margin), int(h * margin)
    return img.crop((max(0, x - mx), max(0, y - my), min(img.width, x + w + mx), min(img.height, y + h + my)))


class FaceDeepfakeAnalyzer:
    name = "Detektor Wajah Deepfake"

    def __init__(self, model_id: str, device: str = "auto", weight: float = 1.0):
        self.pipe = LazyHFPipeline("image-classification", model_id, device)
        self.weight = weight

    def score_faces(self, img: Image.Image) -> tuple[list[float], list[tuple[int, int, int, int]]]:
        pipe = self.pipe.get()
        if pipe is None:
            raise RuntimeError(self.pipe.error or "model tidak tersedia")
        boxes = detect_faces(img)
        crops = [crop_face(img, b) for b in boxes]
        scores = [fake_probability(pipe(c, top_k=None)) for c in crops]
        return scores, boxes

    def analyze(self, img: Image.Image) -> ModuleResult:
        try:
            scores, boxes = self.score_faces(img)
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=str(exc))
        if not scores:
            return ModuleResult(
                name=self.name, weight=self.weight, score=None,
                explanation="tidak ada wajah terdeteksi, modul wajah tidak dipakai",
            )
        annotated = img.copy()
        draw = ImageDraw.Draw(annotated)
        for (x, y, w, h), s in zip(boxes, scores, strict=True):
            color = (220, 38, 38) if s >= 0.5 else (22, 163, 74)
            draw.rectangle([x, y, x + w, y + h], outline=color, width=max(2, img.width // 200))
            draw.text((x + 4, y + 4), f"{s:.2f}", fill=color)
        top = max(scores)
        return ModuleResult(
            name=self.name, weight=self.weight, score=round(top, 4),
            explanation=f"{len(scores)} wajah diperiksa; skor tertinggi dipakai ({top:.2f})",
            details={"face_scores": [round(s, 4) for s in scores], "model": self.pipe.model_id},
            evidence=[Evidence(title="Area wajah yang diperiksa (merah = mencurigakan)",
                               png_base64=png_base64(annotated))],
        )


class SyntheticImageAnalyzer:
    name = "Detektor Gambar Buatan AI"

    def __init__(self, model_id: str, device: str = "auto", weight: float = 1.0):
        self.pipe = LazyHFPipeline("image-classification", model_id, device)
        self.weight = weight

    def analyze(self, img: Image.Image) -> ModuleResult:
        pipe = self.pipe.get()
        if pipe is None:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=self.pipe.error or "")
        try:
            score = fake_probability(pipe(img, top_k=None))
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=str(exc))
        return ModuleResult(
            name=self.name, weight=self.weight, score=round(score, 4),
            explanation="probabilitas citra dihasilkan model generatif (GAN/diffusion)",
            details={"model": self.pipe.model_id},
        )


def error_level_analysis(img: Image.Image, quality: int = 90) -> tuple[Image.Image, float]:
    """ELA: simpan ulang JPEG pada kualitas tertentu lalu hitung selisih per piksel.

    Area yang diedit sering memiliki tingkat galat kompresi berbeda dari sekitarnya.
    Skor heuristik = koefisien variasi rata-rata galat per blok 16x16, dipetakan ke [0,1].
    """
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality)
    resaved = Image.open(io.BytesIO(buf.getvalue()))
    diff = ImageChops.difference(img, resaved)
    arr = np.asarray(diff, dtype=np.float32).mean(axis=2)

    h, w = arr.shape
    bs = 16
    hb, wb = h // bs, w // bs
    if hb == 0 or wb == 0:
        return diff, 0.0
    blocks = arr[: hb * bs, : wb * bs].reshape(hb, bs, wb, bs).mean(axis=(1, 3))
    cv = float(blocks.std() / (blocks.mean() + 1e-6))
    score = float(1 / (1 + np.exp(-(cv - 1.5) * 2)))  # heuristik, tidak terkalibrasi

    max_diff = max(1.0, float(arr.max()))
    heat = ImageEnhance.Brightness(diff).enhance(255.0 / max_diff)
    return heat, score


class ELAAnalyzer:
    name = "Error Level Analysis (ELA)"

    def __init__(self, weight: float = 0.0):
        self.weight = weight

    def analyze(self, img: Image.Image) -> ModuleResult:
        try:
            heat, score = error_level_analysis(img)
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=str(exc))
        return ModuleResult(
            name=self.name, weight=self.weight, score=round(score, 4),
            explanation=(
                "heuristik ketidakseragaman galat kompresi; area terang yang kontras dengan sekitarnya "
                "patut dicermati. Ditampilkan sebagai bukti visual, bobot fusi default 0"
            ),
            evidence=[Evidence(title="Heatmap ELA", png_base64=png_base64(heat))],
        )
