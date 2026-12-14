import io

import numpy as np
import pytest
from PIL import Image

from fatabayyanu.analyzers.base import fake_probability, is_fake_label, is_real_label
from fatabayyanu.analyzers.factcheck import build_links, search_claims
from fatabayyanu.analyzers.image import ELAAnalyzer, error_level_analysis
from fatabayyanu.analyzers.metadata import MetadataAnalyzer
from fatabayyanu.analyzers.video import top_k_mean
from fatabayyanu.core.media_router import detect_media_type, suffix_for
from fatabayyanu.schemas import MediaType


@pytest.mark.parametrize("label", ["Fake", "Deepfake", "spoof", "artificial", "AI-generated"])
def test_fake_labels(label):
    assert is_fake_label(label) and not is_real_label(label)


@pytest.mark.parametrize("label", ["Real", "Realism", "bonafide", "human"])
def test_real_labels(label):
    assert is_real_label(label) and not is_fake_label(label)


def test_fake_probability_mapping():
    assert fake_probability([{"label": "Deepfake", "score": 0.8}, {"label": "Realism", "score": 0.2}]) == \
        pytest.approx(0.8)
    assert fake_probability([{"label": "human", "score": 0.9}, {"label": "artificial", "score": 0.1}]) == \
        pytest.approx(0.1)
    with pytest.raises(ValueError):
        fake_probability([{"label": "LABEL_0", "score": 1.0}])


def test_ela_outputs_heatmap_and_bounded_score(jpeg_bytes):
    img = Image.open(io.BytesIO(jpeg_bytes)).convert("RGB")
    heat, score = error_level_analysis(img)
    assert heat.size == img.size and 0.0 <= score <= 1.0
    res = ELAAnalyzer().analyze(img)
    assert res.evidence and res.weight == 0.0


def _jpeg_with_software(software: str) -> tuple[bytes, Image.Image]:
    img = Image.fromarray(np.full((32, 32, 3), 128, dtype=np.uint8))
    exif = Image.Exif()
    exif[0x0131] = software  # tag Software
    buf = io.BytesIO()
    img.save(buf, "JPEG", exif=exif)
    return buf.getvalue(), img


def test_metadata_detects_editing_software():
    data, img = _jpeg_with_software("Adobe Photoshop 25.0")
    res = MetadataAnalyzer().analyze(data, img)
    assert res.score == pytest.approx(0.65) and "photoshop" in res.details["editing_software_markers"]


def test_metadata_detects_ai_generator():
    data, img = _jpeg_with_software("Midjourney v6")
    res = MetadataAnalyzer().analyze(data, img)
    assert res.score >= 0.9 and res.details["explicit_ai_declaration"]


def test_missing_metadata_is_not_evidence(jpeg_bytes):
    """Kejujuran: EXIF kosong (WhatsApp) tidak boleh dijadikan bukti manipulasi."""
    img = Image.open(io.BytesIO(jpeg_bytes))
    res = MetadataAnalyzer().analyze(jpeg_bytes, img)
    assert res.score is None
    assert len(res.details["sha256"]) == 64 and res.details["phash"]


def test_media_router(jpeg_bytes):
    assert detect_media_type(jpeg_bytes) == MediaType.IMAGE
    assert detect_media_type(b"OggS" + b"\0" * 60) == MediaType.AUDIO
    assert detect_media_type(b"\0\0\0\x18ftypmp42" + b"\0" * 40) == MediaType.VIDEO
    assert detect_media_type(b"\0\0\0\x18ftypM4A " + b"\0" * 40) == MediaType.AUDIO
    assert detect_media_type(b"xxxx", "a.mp3") == MediaType.AUDIO
    assert detect_media_type(b"xxxx", "a.txt") == MediaType.UNKNOWN
    assert suffix_for(MediaType.AUDIO, None) == ".ogg"
    assert suffix_for(MediaType.VIDEO, "v.MOV") == ".mov"


def test_factcheck_links():
    links = build_links(MediaType.IMAGE, "ustadz X mengatakan Y")
    labels = " ".join(link.label for link in links)
    assert "TinEye" in labels and "TurnBackHoax" in labels
    assert all(link.url.startswith("https://") for link in links)
    assert build_links(MediaType.AUDIO, None)


def test_factcheck_api_skipped_without_key():
    assert search_claims("apa saja", api_key="") == []


def test_video_top_k_mean():
    assert top_k_mean([0.1, 0.9, 0.8, 0.7, 0.2]) == pytest.approx(0.8)
