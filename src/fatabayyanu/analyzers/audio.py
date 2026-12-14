"""Analisis audio: deteksi suara sintetis / kloning suara (anti-spoofing) + spektrogram."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np

from fatabayyanu.analyzers.base import LazyHFPipeline, fake_probability, png_base64
from fatabayyanu.schemas import Evidence, ModuleResult

SAMPLE_RATE = 16_000


def ffmpeg_exe() -> str:
    """ffmpeg dibundel lewat paket imageio-ffmpeg sehingga tidak perlu instal manual."""
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def decode_audio(path: str | Path, max_seconds: int = 60) -> np.ndarray:
    """Decode audio/video apa pun (OGG/Opus voice note, MP3, M4A, MP4) ke mono 16 kHz float32."""
    from scipy.io import wavfile

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "audio.wav"
        cmd = [
            ffmpeg_exe(), "-nostdin", "-loglevel", "error", "-y", "-i", str(path),
            "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE), "-t", str(max_seconds), "-f", "wav", str(out),
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=120)
        if proc.returncode != 0 or not out.exists() or out.stat().st_size <= 44:
            raise ValueError("tidak ada trek audio yang dapat dibaca")
        _, data = wavfile.read(out)
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32768.0
    return data.astype(np.float32)


def chunk_audio(wave: np.ndarray, seconds: float = 6.0, min_seconds: float = 1.0) -> list[np.ndarray]:
    size = int(seconds * SAMPLE_RATE)
    chunks = [wave[i : i + size] for i in range(0, len(wave), size)]
    return [c for c in chunks if len(c) >= min_seconds * SAMPLE_RATE]


def spectrogram_png(wave: np.ndarray) -> str:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import spectrogram

    f, t, sxx = spectrogram(wave, fs=SAMPLE_RATE, nperseg=512, noverlap=384)
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.pcolormesh(t, f, 10 * np.log10(sxx + 1e-10), shading="auto", cmap="magma")
    ax.set_xlabel("Waktu (detik)")
    ax.set_ylabel("Frekuensi (Hz)")
    ax.set_title("Spektrogram suara")
    out = png_base64(fig)
    plt.close(fig)
    return out


class AudioSpoofAnalyzer:
    name = "Detektor Suara Sintetis (Voice Clone)"

    def __init__(self, model_id: str, device: str = "auto", weight: float = 1.0, max_seconds: int = 60):
        self.pipe = LazyHFPipeline("audio-classification", model_id, device)
        self.weight = weight
        self.max_seconds = max_seconds

    def analyze_wave(self, wave: np.ndarray) -> ModuleResult:
        pipe = self.pipe.get()
        if pipe is None:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=self.pipe.error or "")
        chunks = chunk_audio(wave)
        if not chunks:
            return ModuleResult(name=self.name, weight=self.weight, score=None,
                                explanation="durasi suara terlalu pendek (< 1 detik)")
        try:
            scores = [
                fake_probability(pipe({"raw": c, "sampling_rate": SAMPLE_RATE}, top_k=None)) for c in chunks
            ]
        except Exception as exc:
            return ModuleResult(name=self.name, available=False, weight=self.weight, explanation=str(exc))
        mean = float(np.mean(scores))
        return ModuleResult(
            name=self.name, weight=self.weight, score=round(mean, 4),
            explanation=f"rata-rata {len(scores)} potongan @6 detik (maks potongan {max(scores):.2f})",
            details={"chunk_scores": [round(s, 4) for s in scores], "model": self.pipe.model_id,
                     "duration_s": round(len(wave) / SAMPLE_RATE, 2)},
            evidence=[Evidence(title="Spektrogram", png_base64=spectrogram_png(wave))],
        )

    def analyze(self, path: str | Path) -> ModuleResult:
        try:
            wave = decode_audio(path, self.max_seconds)
        except Exception as exc:
            return ModuleResult(name=self.name, weight=self.weight, score=None, explanation=str(exc))
        return self.analyze_wave(wave)
