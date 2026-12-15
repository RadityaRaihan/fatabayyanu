# 🔎 Fatabayyanu — Aplikasi Web Verifikasi Deepfake Berbasis Tabayyun

> *"Periksa dulu, baru sebarkan."* — terinspirasi QS. Al-Hujurat: 6 (فَتَبَيَّنُوا)

Fatabayyanu adalah aplikasi **web** verifikasi interaktif yang membantu masyarakat memeriksa indikasi **deepfake wajah, kloning suara, dan gambar buatan AI** sebelum menyebarkannya. Fokusnya adalah mencegah fitnah, namimah, dan pembunuhan karakter terhadap tokoh dakwah maupun masyarakat umum (*Hifz al-'Irdh*).

Tugas Besar Mata Kuliah **ICT dan Islam**, Program Studi Teknik Informatika, Topik C.

**Coba langsung:** https://fatabayyanu.streamlit.app/

## ✨ Fitur

| Fitur | Keterangan |
|---|---|
| 🖼️ Analisis foto | Detektor wajah deepfake (ViT), detektor gambar buatan AI, Error Level Analysis + heatmap |
| 🎙️ Analisis suara | Detektor suara sintetis/kloning (wav2vec2) per potongan 6 detik + spektrogram |
| 🎬 Analisis video | Sampling 12 frame (detektor wajah) + analisis trek audio |
| 🧾 Metadata forensik | SHA-256, perceptual hash, EXIF/XMP, jejak software edit, penanda AI generatif, manifest C2PA |
| 🔗 Penelusuran fakta | Tautan reverse image search, TurnBackHoax, CekFakta, Komdigi, Google Fact Check (API opsional) |
| ⚖️ **Tabayyun Engine** | Fusi skor → kalibrasi → **tiga tingkat verdict**, tanpa vonis mutlak |
| 🤲 Anti-namimah | Nudge menahan diri; teks untuk dibagikan hanya muncul bila tidak ditemukan indikasi |
| 🔒 Privasi | Persetujuan wajib, media dihapus otomatis, ID sesi di-hash, tanpa face recognition, permintaan identifikasi ("siapa orang ini?") ditolak |
| 🙋 Human-in-the-loop | Tombol "Minta tinjauan manusia" |

## 🏗️ Arsitektur

```mermaid
flowchart LR
    U[Pengguna] --> WEB[Web Streamlit]
    WEB -->|HTTP multipart| API[FastAPI /v1/analyze]
    API --> G{Consent &<br/>rate limit}
    G --> R[Media Router]
    R -->|foto| I[Wajah Deepfake · Gambar AI · ELA]
    R -->|suara| A[Voice-Clone Detector · Spektrogram]
    R -->|video| V[Frame sampling + trek audio]
    R --> M[Metadata Forensik]
    I & A & V & M --> T[Tabayyun Engine<br/>fusi → kalibrasi → 3 verdict]
    T --> F[Fact-Check Linker]
    T --> L[(Audit log: hash + verdict)]
    R -.-> S[(Temp storage<br/>auto-delete TTL)]
    T --> API
```

**Rumus Tabayyun Engine**

- Fusi: $s=\frac{\sum_i w_i s_i}{\sum_i w_i}$ (hanya modul yang memberi sinyal)
- Kalibrasi: $\hat p=\sigma\big(\mathrm{logit}(s)/T\big)$
- Verdict: $\hat p \ge \tau_{high}$ → 🟥 Indikasi Kuat · $\tau_{low}\le\hat p<\tau_{high}$ → 🟨 Meragukan · $\hat p<\tau_{low}$ → 🟩 Tidak Ditemukan Indikasi
- $\tau_{high}$ dipilih dengan meminimalkan $C=c_{FP}\cdot FP+c_{FN}\cdot FN$, dengan $c_{FP}=3>c_{FN}=1$

## 📁 Struktur

```
src/fatabayyanu/
  api.py                  REST API (FastAPI)
  config.py               konfigurasi (.env)
  schemas.py              skema Pydantic
  core/                   tabayyun_engine, pipeline, media_router, messages_id
  analyzers/              image, audio, video, metadata, factcheck
  privacy/                ttl_storage, guards (consent, hash, anti-identifikasi, rate limit)
  persistence.py          audit log SQLite
  channels/               web_app; telegram_bot + formatting (eksperimental, lihat catatan di bawah)
evaluation/               evaluate, calibrate, metrics, bias_audit
tests/                    unit + integration
```

## 🚀 Instalasi (Windows / PowerShell)

Prasyarat: Python 3.12 (PyTorch belum mendukung 3.13+ di semua platform), GPU NVIDIA opsional.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128   # GPU
# atau: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-dev.txt
pip install -e .
copy .env.example .env    # lalu isi FTB_USER_HASH_SECRET dengan string acak
```

ffmpeg tidak perlu dipasang manual karena sudah dibundel oleh `imageio-ffmpeg`.

## ▶️ Menjalankan

Buka dua terminal (keduanya dengan venv aktif):

```powershell
python -m fatabayyanu.api                                   # 1. API → http://127.0.0.1:8000/docs
streamlit run src/fatabayyanu/channels/web_app.py           # 2. Web → http://localhost:8501
```

Saat pertama kali dijalankan, model diunduh dari Hugging Face (±1 GB) dan disimpan di cache.

Dengan Docker: `docker compose up --build`

Hanya web, tanpa menjalankan API terpisah: `streamlit run streamlit_app.py`. API akan dijalankan otomatis di dalam proses web, di port lokal acak yang tidak terbuka ke luar.

## ☁️ Deploy ke Streamlit Community Cloud

Demo online: https://fatabayyanu.streamlit.app/

1. Buka https://share.streamlit.io, login dengan GitHub, lalu pilih **Create app → Deploy a public app from GitHub**.
2. Isi **Repository** dengan repo ini, **Branch** `main`, dan **Main file path** `streamlit_app.py`.
3. Di **Advanced settings**:
   - pilih **Python 3.12**;
   - isi **Secrets** dengan `FTB_USER_HASH_SECRET = "<string acak panjang>"`.
4. Klik **Deploy**. Build pertama memasang torch versi CPU dan mengunduh model, jadi butuh beberapa menit.

Folder `deploy/huggingface/` berisi image Docker satu container (API + web, port 7860) untuk host berbasis Docker. Docker Space di Hugging Face butuh langganan PRO.

**Catatan kanal Telegram.** Repo ini juga memuat kode bot Telegram (`channels/telegram_bot.py`) yang memakai API yang sama. Bot ini **tidak** termasuk purwarupa yang didemokan dan dievaluasi, karena belum diuji dengan token asli. Prototipe resmi kami adalah aplikasi web.

## 📡 API

Dokumentasi interaktif tersedia di `http://127.0.0.1:8000/docs`.

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/v1/health` | status & model yang dimuat |
| GET | `/v1/about` | teks dasar tabayyun & kebijakan privasi |
| POST | `/v1/analyze` | multipart: `file`, `consent` (wajib `true`), `caption`, `channel`, `user_ref` |
| POST | `/v1/report` | JSON `{analysis_id, reason}`: ajukan tinjauan manual |
| POST | `/v1/forget` | form `user_ref`: hak hapus/anonimisasi riwayat |

Contoh:

```powershell
curl.exe -F "file=@contoh.jpg" -F "consent=true" -F "caption=video ustadz X" http://127.0.0.1:8000/v1/analyze
```

Contoh respons (dipangkas):

```json
{
  "analysis_id": "3f1c…",
  "media_type": "image",
  "tabayyun": {
    "verdict": "meragukan_perlu_tabayyun",
    "calibrated_score": 0.61,
    "headline": "🟨 Meragukan — Perlu Tabayyun Lebih Lanjut",
    "nudge": "⏸️ Sebaiknya jangan diteruskan dulu…",
    "allow_share": false,
    "reasons": ["[Detektor Wajah Deepfake] skor 0.64 — 1 wajah diperiksa…"]
  },
  "modules": [ … ],
  "factcheck_links": [ … ]
}
```

## 🧪 Pengujian & Evaluasi

```powershell
pytest --cov                        # unit + integrasi (tanpa unduh model)
ruff check src tests evaluation

# Evaluasi dengan model nyata (susun data sesuai data/README.md)
python evaluation/evaluate.py --split val  --modality image
python evaluation/calibrate.py --predictions evaluation/results/predictions_val_image.csv
python evaluation/evaluate.py --split test --modality image
python evaluation/evaluate.py --split test --modality image --robustness whatsapp
```

Keluaran di `evaluation/results/`: `metrics_*.json` (Accuracy, Precision, Recall, F1, ROC-AUC, EER, ECE, latensi, distribusi tiga verdict, **tingkat salah tuduh**, audit bias), serta `roc_*.png`, `confusion_*.png`, dan `hist_*.png`.

## 🕌 Etika & Syariah

Lihat [ETHICS.md](ETHICS.md) untuk landasan dalil dan **traceability matrix** (dalil → requirement → kode → test).

## 🤝 Tim

| Nama | Peran |
|---|---|
| [Raditya Raihan] | Project Leader & Sharia Compliance Analyst |
| [Raihan Alfarizi | Lead Software Engineer / AI Developer |
| [Raflhy Nur Ramadhan | Data Engineer , QA & UI/UX |

## 📜 Lisensi & Atribusi

Kode: MIT. Model pihak ketiga mengikuti lisensi masing-masing (lihat [TRANSPARENCY_DECLARATION.md](TRANSPARENCY_DECLARATION.md)).

> **Disclaimer:** Fatabayyanu adalah alat bantu (*wasilah*) untuk tabayyun, bukan hakim kebenaran. Hasil AI dapat keliru.
