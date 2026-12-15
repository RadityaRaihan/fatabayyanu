import sys, numpy as np
from fatabayyanu.config import get_settings
from fatabayyanu.analyzers.audio import AudioSpoofAnalyzer, decode_audio, SAMPLE_RATE
s = get_settings(); a = AudioSpoofAnalyzer(s.audio_model_id, s.device)
rng = np.random.default_rng(0)
def sc(w): return round(a.analyze_wave(w.astype(np.float32)).score, 4)
def trim(w):
    f = 800; n = len(w)//f*f; fr = w[:n].reshape(-1, f); keep = 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9) > -45
    return fr[keep].reshape(-1)
for p in sys.argv[1:]:
    w = decode_audio(p); out = {"asli": sc(w)}
    for db in (-60, -50, -40, -30):
        out[f"noise {db}dB"] = sc(w + rng.normal(0, 10**(db/20), len(w)))
    out["hening dibuang"] = sc(trim(w))
    out["volume 50%"] = sc(w*0.5)
    print(p.split("/")[-1][:28], out)
