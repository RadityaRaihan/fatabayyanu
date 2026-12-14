"""Menentukan jenis media dari isi file (magic bytes), bukan hanya dari nama file."""

from __future__ import annotations

from fatabayyanu.schemas import MediaType

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".heic"}
AUDIO_EXT = {".ogg", ".oga", ".opus", ".mp3", ".wav", ".m4a", ".aac", ".flac", ".amr"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".3gp", ".m4v"}


def sniff(data: bytes) -> MediaType:
    head = data[:64]
    if head.startswith(b"\xff\xd8\xff") or head.startswith(b"\x89PNG") or head[:4] in (b"GIF8", b"BM\x00\x00"):
        return MediaType.IMAGE
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return MediaType.IMAGE
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return MediaType.AUDIO
    if head.startswith(b"OggS") or head.startswith(b"ID3") or head.startswith(b"fLaC") or head[:2] == b"\xff\xfb":
        return MediaType.AUDIO
    if head.startswith(b"#!AMR"):
        return MediaType.AUDIO
    if head[4:8] == b"ftyp":
        brand = head[8:12]
        if brand in (b"M4A ", b"M4B "):
            return MediaType.AUDIO
        if brand.startswith(b"hei") or brand in (b"mif1", b"heic"):
            return MediaType.IMAGE
        return MediaType.VIDEO
    if head.startswith(b"\x1a\x45\xdf\xa3"):  # Matroska / WebM
        return MediaType.VIDEO
    return MediaType.UNKNOWN


def detect_media_type(data: bytes, filename: str | None = None, content_type: str | None = None) -> MediaType:
    sniffed = sniff(data)
    if sniffed != MediaType.UNKNOWN:
        return sniffed
    ext = ("." + filename.rsplit(".", 1)[-1].lower()) if filename and "." in filename else ""
    ct = (content_type or "").lower()
    if ext in IMAGE_EXT or ct.startswith("image/"):
        return MediaType.IMAGE
    if ext in AUDIO_EXT or ct.startswith("audio/"):
        return MediaType.AUDIO
    if ext in VIDEO_EXT or ct.startswith("video/"):
        return MediaType.VIDEO
    return MediaType.UNKNOWN


def suffix_for(media_type: MediaType, filename: str | None) -> str:
    if filename and "." in filename:
        ext = "." + filename.rsplit(".", 1)[-1].lower()
        if ext in IMAGE_EXT | AUDIO_EXT | VIDEO_EXT:
            return ext
    return {MediaType.IMAGE: ".jpg", MediaType.AUDIO: ".ogg", MediaType.VIDEO: ".mp4"}.get(media_type, "")
