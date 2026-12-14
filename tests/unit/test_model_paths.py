"""Menguji jalur analyzer berbasis model dengan pipeline palsu (tanpa unduh model)."""

import io

import numpy as np
import pytest
from PIL import Image
from scipy.io import wavfile

from fatabayyanu.analyzers import image as image_mod
from fatabayyanu.analyzers.audio import AudioSpoofAnalyzer, chunk_audio, decode_audio
from fatabayyanu.analyzers.base import LazyHFPipeline, png_base64, resolve_device
from fatabayyanu.analyzers.image import FaceDeepfakeAnalyzer, SyntheticImageAnalyzer, crop_face, detect_faces
from fatabayyanu.analyzers.video import VideoFrameAnalyzer, sample_frames, timeline_png


def fake_pipe(fake_score: float):
    def _call(_inp, top_k=None):
        return [{"label": "Fake", "score": fake_score}, {"label": "Real", "score": 1 - fake_score}]
    return _call


def with_pipe(analyzer, pipe):
    analyzer.pipe._pipe = pipe
    return analyzer


@pytest.fixture
def wav_path(tmp_path):
    t = np.linspace(0, 8, 8 * 16000, endpoint=False)
    wave = (0.3 * np.sin(2 * np.pi * 220 * t) * 32767).astype(np.int16)
    p = tmp_path / "tone.wav"
    wavfile.write(p, 16000, wave)
    return p


@pytest.fixture
def video_path(tmp_path):
    import cv2

    p = tmp_path / "v.mp4"
    vw = cv2.VideoWriter(str(p), cv2.VideoWriter_fourcc(*"mp4v"), 10, (64, 64))
    for i in range(20):
        vw.write(np.full((64, 64, 3), i * 10, dtype=np.uint8))
    vw.release()
    return p


def test_decode_and_chunk_audio(wav_path):
    wave = decode_audio(wav_path, max_seconds=60)
    assert wave.dtype == np.float32 and abs(len(wave) / 16000 - 8) < 0.1
    assert len(chunk_audio(wave)) == 2  # 6 dtk + 2 dtk


def test_decode_audio_rejects_garbage(tmp_path):
    p = tmp_path / "x.ogg"
    p.write_bytes(b"bukan audio")
    with pytest.raises(ValueError):
        decode_audio(p)


def test_audio_analyzer_with_fake_model(wav_path):
    a = with_pipe(AudioSpoofAnalyzer("stub"), fake_pipe(0.8))
    res = a.analyze(wav_path)
    assert res.score == pytest.approx(0.8) and res.evidence
    assert len(res.details["chunk_scores"]) == 2


def test_audio_too_short_gives_no_signal():
    a = with_pipe(AudioSpoofAnalyzer("stub"), fake_pipe(0.8))
    assert a.analyze_wave(np.zeros(8000, dtype=np.float32)).score is None


def test_audio_unreadable_file_gives_no_signal(tmp_path):
    p = tmp_path / "x.ogg"
    p.write_bytes(b"rusak")
    res = with_pipe(AudioSpoofAnalyzer("stub"), fake_pipe(0.8)).analyze(p)
    assert res.score is None and res.available


def test_model_load_failure_is_graceful():
    lazy = LazyHFPipeline("image-classification", "model/yang-tidak-ada-xyz", "cpu")
    lazy._error = "gagal memuat"
    res = SyntheticImageAnalyzer("x").analyze(Image.new("RGB", (32, 32)))
    assert res is not None
    a = SyntheticImageAnalyzer("x")
    a.pipe = lazy
    out = a.analyze(Image.new("RGB", (32, 32)))
    assert out.available is False and "gagal" in out.explanation


def test_synthetic_analyzer(jpeg_bytes):
    a = with_pipe(SyntheticImageAnalyzer("stub"), fake_pipe(0.3))
    assert a.analyze(Image.open(io.BytesIO(jpeg_bytes))).score == pytest.approx(0.3)


def test_face_analyzer_no_face_gives_no_signal(jpeg_bytes):
    a = with_pipe(FaceDeepfakeAnalyzer("stub"), fake_pipe(0.9))
    res = a.analyze(Image.open(io.BytesIO(jpeg_bytes)).convert("RGB"))
    assert res.score is None and "tidak ada wajah" in res.explanation


def test_face_analyzer_uses_max_face(monkeypatch, jpeg_bytes):
    monkeypatch.setattr(image_mod, "detect_faces", lambda img: [(10, 10, 40, 40), (60, 60, 30, 30)])
    scores = iter([0.2, 0.7])
    a = with_pipe(FaceDeepfakeAnalyzer("stub"), lambda c, top_k=None: fake_pipe(next(scores))(c))
    res = a.analyze(Image.open(io.BytesIO(jpeg_bytes)).convert("RGB"))
    assert res.score == pytest.approx(0.7) and res.evidence


def test_detect_and_crop_helpers(jpeg_bytes):
    img = Image.open(io.BytesIO(jpeg_bytes)).convert("RGB")
    assert detect_faces(img) == []
    assert crop_face(img, (0, 0, 200, 200)).size == img.size


def test_video_sampling_and_analyzer(monkeypatch, video_path):
    frames = sample_frames(video_path, 5)
    assert len(frames) == 5
    monkeypatch.setattr(image_mod, "detect_faces", lambda img: [(0, 0, 32, 32)])
    face = with_pipe(FaceDeepfakeAnalyzer("stub"), fake_pipe(0.6))
    res = VideoFrameAnalyzer(face, 4).analyze(video_path)
    assert res.score == pytest.approx(0.6) and res.evidence


def test_video_without_faces(video_path):
    face = with_pipe(FaceDeepfakeAnalyzer("stub"), fake_pipe(0.6))
    assert VideoFrameAnalyzer(face, 4).analyze(video_path).score is None


def test_video_unreadable(tmp_path):
    p = tmp_path / "x.mp4"
    p.write_bytes(b"bukan video")
    face = with_pipe(FaceDeepfakeAnalyzer("stub"), fake_pipe(0.6))
    assert VideoFrameAnalyzer(face).analyze(p).available is False


def test_misc_helpers():
    assert resolve_device("cpu") == -1
    assert resolve_device("auto") in (-1, 0)
    assert timeline_png([0.1, None, 0.9])
    assert png_base64(Image.new("RGB", (4, 4)))
