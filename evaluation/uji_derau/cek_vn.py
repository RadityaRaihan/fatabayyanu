import sys, subprocess, json, numpy as np
from fatabayyanu.config import get_settings
from fatabayyanu.analyzers.audio import AudioSpoofAnalyzer, decode_audio, ffmpeg_exe, SAMPLE_RATE
s = get_settings(); a = AudioSpoofAnalyzer(s.audio_model_id, s.device)
for p in sys.argv[1:]:
    info = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", p], capture_output=True, text=True).stderr
    stream = [l.strip() for l in info.splitlines() if "Audio:" in l]
    w = decode_audio(p)
    rms = np.sqrt(np.mean(w**2)); peak = np.max(np.abs(w))
    # noise floor: 10th percentile of 50ms frame RMS
    f = w[: len(w)//800*800].reshape(-1, 800); fr = np.sqrt((f**2).mean(1)) + 1e-9
    floor_db = 20*np.log10(np.percentile(fr, 10)); speech_db = 20*np.log10(np.percentile(fr, 90))
    silence = float((20*np.log10(fr) < -50).mean())
    # spectral rolloff of whole clip
    spec = np.abs(np.fft.rfft(w)); fq = np.fft.rfftfreq(len(w), 1/SAMPLE_RATE); c = np.cumsum(spec**2); roll = fq[np.searchsorted(c, 0.99*c[-1])]
    r = a.analyze_wave(w)
    print(json.dumps({"file": p.split("/")[-1], "stream": stream, "durasi_s": round(len(w)/SAMPLE_RATE,1),
        "skor": round(r.score,4) if r.score is not None else None, "per_6s": r.details.get("chunk_scores"),
        "noise_floor_dB": round(floor_db,1), "suara_dB": round(speech_db,1), "SNR_kasar_dB": round(speech_db-floor_db,1),
        "porsi_hening_digital": round(silence,2), "rolloff99_Hz": int(roll), "peak": round(float(peak),3)}, ensure_ascii=False, default=float))
