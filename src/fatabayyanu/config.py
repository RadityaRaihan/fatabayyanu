"""Konfigurasi terpusat (dibaca dari environment / file .env).

Semua angka yang berdampak etis (threshold, TTL, bobot) sengaja diletakkan di sini
agar dapat diaudit dan dijelaskan di laporan, bukan tersebar di dalam kode.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="FTB_", extra="ignore")

    # --- Model pralatih (Hugging Face). Dapat diganti tanpa mengubah kode. ---
    face_model_id: str = "prithivMLmods/Deep-Fake-Detector-v2-Model"
    synthetic_model_id: str = "Organika/sdxl-detector"
    audio_model_id: str = "abhishtagatya/wav2vec2-base-960h-itw-deepfake"
    device: str = "auto"  # "auto" | "cpu" | "cuda"

    # --- Tabayyun Engine ---
    # Dua ambang batas -> tiga tingkat verdict. Nilai default konservatif
    # (tau_high tinggi) agar sistem jarang menuduh konten asli sebagai palsu.
    tau_low: float = 0.35
    tau_high: float = 0.80
    temperature: float = 1.0  # temperature scaling; diisi oleh training/calibrate.py
    calibration_file: str = "evaluation/results/calibration.json"

    # Bobot fusi per modul. ELA = 0 karena heuristik tak terkalibrasi:
    # ditampilkan sebagai bukti visual untuk manusia, bukan penentu verdict.
    weight_face: float = 1.0
    weight_synthetic: float = 1.0
    weight_audio: float = 1.0
    weight_ela: float = 0.0
    weight_metadata: float = 0.5

    # --- Privasi & amanah data ---
    media_ttl_seconds: int = 600
    temp_dir: str = ".tmp_media"
    audit_db_path: str = "data/audit_log.sqlite3"
    user_hash_secret: str = "ganti-dengan-rahasia-acak"  # noqa: S105 - wajib diganti via .env

    # --- Batasan operasional ---
    max_upload_mb: int = 20
    rate_limit_per_minute: int = 6
    max_audio_seconds: int = 60
    video_frames: int = 12

    # --- Kanal & integrasi ---
    api_url: str = "http://127.0.0.1:8000"
    telegram_token: str = ""
    google_factcheck_api_key: str = ""

    def load_calibration(self) -> None:
        """Timpa temperature & threshold dengan hasil kalibrasi bila file tersedia."""
        path = Path(self.calibration_file)
        if not path.exists():
            return
        data = json.loads(path.read_text(encoding="utf-8"))
        self.temperature = float(data.get("temperature", self.temperature))
        self.tau_low = float(data.get("tau_low", self.tau_low))
        self.tau_high = float(data.get("tau_high", self.tau_high))


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.load_calibration()
    return settings
