"""Komponen bersama analyzer: pemuatan model Hugging Face yang aman & pemetaan label."""

from __future__ import annotations

import base64
import io
import logging
import threading
from typing import Any

logger = logging.getLogger(__name__)

FAKE_KEYWORDS = (
    "fake", "deepfake", "spoof", "artificial", "synthetic", "generated",
    "manipulated", "ai", "aigenerated", "ai-generated", "ai_generated", "forged",
)
REAL_KEYWORDS = ("real", "realism", "bonafide", "bona-fide", "bona_fide", "human", "authentic", "genuine")


def _norm(label: str) -> str:
    return label.strip().lower().replace(" ", "")


def is_fake_label(label: str) -> bool:
    lab = _norm(label)
    if any(lab == k or lab.startswith(k) for k in REAL_KEYWORDS):
        return False
    return any(k in lab for k in FAKE_KEYWORDS)


def is_real_label(label: str) -> bool:
    lab = _norm(label)
    return any(lab == k or lab.startswith(k) for k in REAL_KEYWORDS)


def fake_probability(predictions: list[dict[str, Any]]) -> float:
    """Ubah keluaran pipeline HF [{label, score}, ...] menjadi P(manipulasi).

    Model berbeda memakai nama label berbeda ("Deepfake"/"Realism", "artificial"/"human",
    "spoof"/"bonafide"), sehingga pemetaan dilakukan berbasis kata kunci.
    """
    fake = sum(p["score"] for p in predictions if is_fake_label(p["label"]))
    real = sum(p["score"] for p in predictions if is_real_label(p["label"]))
    if fake == 0 and real == 0:
        raise ValueError(f"Label model tidak dikenali: {[p['label'] for p in predictions]}")
    if fake + real == 0:
        return 0.5
    return float(fake / (fake + real))


def resolve_device(device: str) -> int:
    """Kembalikan indeks device untuk pipeline transformers (-1 = CPU)."""
    if device == "cpu":
        return -1
    try:
        import torch

        if torch.cuda.is_available():
            return 0
    except Exception:  # pragma: no cover - torch tidak terpasang
        logger.warning("torch tidak tersedia; memakai CPU")
    if device == "cuda":
        logger.warning("CUDA diminta tetapi tidak tersedia; memakai CPU.")
    return -1


class LazyHFPipeline:
    """Memuat pipeline Hugging Face sekali saja (thread-safe) dan mencatat kegagalan
    tanpa membuat aplikasi crash (graceful degradation)."""

    def __init__(self, task: str, model_id: str, device: str = "auto"):
        self.task = task
        self.model_id = model_id
        self.device = device
        self._pipe = None
        self._error: str | None = None
        self._lock = threading.Lock()

    @property
    def error(self) -> str | None:
        return self._error

    def get(self):
        if self._pipe is not None or self._error is not None:
            return self._pipe
        with self._lock:
            if self._pipe is None and self._error is None:
                try:
                    from transformers import pipeline

                    self._pipe = pipeline(self.task, model=self.model_id, device=resolve_device(self.device))
                    logger.info("Model dimuat: %s", self.model_id)
                except Exception as exc:  # jaringan putus, model dihapus, dll.
                    self._error = f"gagal memuat model {self.model_id}: {exc}"
                    logger.exception(self._error)
        return self._pipe


def png_base64(fig_or_image) -> str:
    """Encode PIL Image atau matplotlib Figure ke PNG base64."""
    buf = io.BytesIO()
    if hasattr(fig_or_image, "savefig"):
        fig_or_image.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    else:
        fig_or_image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")
