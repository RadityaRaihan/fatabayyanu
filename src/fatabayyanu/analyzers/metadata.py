"""Metadata forensik: hash, EXIF/XMP, jejak software edit, dan penanda C2PA / AI generatif.

Prinsip kejujuran: ketiadaan EXIF BUKAN bukti manipulasi (WhatsApp/Telegram menghapus
EXIF secara otomatis), sehingga dalam kasus itu modul ini tidak memberi skor (None).
"""

from __future__ import annotations

import hashlib
import io
import re

from fatabayyanu.schemas import ModuleResult

AI_GENERATOR_MARKERS = (
    "stable diffusion", "midjourney", "dall-e", "dall·e", "dalle", "adobe firefly",
    "comfyui", "automatic1111", "novelai", "leonardo.ai", "trainedalgorithmicmedia",
    "compositewithtrainedalgorithmicmedia",
)
EDITING_SOFTWARE_MARKERS = (
    "photoshop", "gimp", "lightroom", "snapseed", "picsart", "faceapp", "facetune",
    "canva", "pixlr", "affinity", "meitu", "remini",
)


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def perceptual_hash(img) -> str | None:
    try:
        import imagehash

        return str(imagehash.phash(img))
    except Exception:
        return None


def read_exif(data: bytes) -> dict[str, str]:
    from PIL import ExifTags, Image

    out: dict[str, str] = {}
    try:
        img = Image.open(io.BytesIO(data))
        exif = img.getexif()
        for tag_id, value in exif.items():
            tag = ExifTags.TAGS.get(tag_id, str(tag_id))
            if isinstance(value, bytes):
                continue
            out[tag] = str(value)[:200]
        for key, value in (img.info or {}).items():  # PNG text chunk, mis. "parameters" dari SD
            if isinstance(value, str) and key.lower() not in ("icc_profile", "exif"):
                out[f"info:{key}"] = value[:300]
    except Exception as exc:  # metadata rusak tidak boleh menggagalkan analisis
        out["_error"] = str(exc)[:200]
    return out


def find_markers(raw_text: str, markers: tuple[str, ...]) -> list[str]:
    low = raw_text.lower()
    return sorted({m for m in markers if m in low})


def has_c2pa_manifest(data: bytes) -> bool:
    """Deteksi keberadaan manifest C2PA (JUMBF). Ini hanya deteksi keberadaan,
    bukan validasi tanda tangan kriptografis (gunakan c2patool untuk validasi penuh)."""
    return b"c2pa" in data[:2_000_000] and b"jumb" in data[:2_000_000]


def xmp_text(data: bytes) -> str:
    m = re.search(rb"<x:xmpmeta.*?</x:xmpmeta>", data[:2_000_000], re.S)
    return m.group(0).decode("utf-8", "ignore") if m else ""


class MetadataAnalyzer:
    name = "Metadata Forensik"

    def __init__(self, weight: float = 0.5):
        self.weight = weight

    def analyze(self, data: bytes, img=None) -> ModuleResult:
        exif = read_exif(data) if img is not None else {}
        xmp = xmp_text(data)
        haystack = " ".join(f"{k}={v}" for k, v in exif.items()) + " " + xmp
        ai_markers = find_markers(haystack, AI_GENERATOR_MARKERS)
        edit_markers = find_markers(haystack, EDITING_SOFTWARE_MARKERS)
        c2pa = has_c2pa_manifest(data)

        details = {
            "sha256": sha256_hex(data),
            "phash": perceptual_hash(img) if img is not None else None,
            "exif_fields": len(exif),
            "exif_sample": {k: exif[k] for k in list(exif)[:12]},
            "software": exif.get("Software"),
            "c2pa_manifest_present": c2pa,
            "ai_generator_markers": ai_markers,
            "editing_software_markers": edit_markers,
            "explicit_ai_declaration": bool(ai_markers),
        }

        if ai_markers:
            return ModuleResult(
                name=self.name, weight=self.weight, score=0.95, details=details,
                explanation=f"metadata mencantumkan penanda AI generatif: {', '.join(ai_markers)}",
            )
        if edit_markers:
            return ModuleResult(
                name=self.name, weight=self.weight, score=0.65, details=details,
                explanation=(f"ada jejak software penyunting ({', '.join(edit_markers)}); "
                             "suntingan belum tentu manipulasi isi"),
            )
        if not exif and not xmp:
            return ModuleResult(
                name=self.name, weight=self.weight, score=None, details=details,
                explanation="metadata kosong (umum pada media yang diteruskan via WhatsApp/Telegram); "
                            "bukan bukti manipulasi",
            )
        return ModuleResult(
            name=self.name, weight=self.weight, score=None, details=details,
            explanation="metadata ada dan tidak memuat penanda penyuntingan/AI",
        )
