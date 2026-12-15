# ETHICS — Integrasi Maqashid Syariah & Tabayyun dalam Kode

> ⚠️ **Wajib diverifikasi oleh Sharia Compliance Analyst sebelum dikutip di laporan.** Teks Arab dan terjemahan ayat dicek di [quran.kemenag.go.id](https://quran.kemenag.go.id); nomor dan derajat hadis dicek di [sunnah.com](https://sunnah.com) atau kitab aslinya; fatwa dicek di [mui.or.id](https://mui.or.id). Bagian bertanda **[PERLU VERIFIKASI]** belum dicek terhadap sumber primer.

## 1. Landasan Syariat

| Kode | Dalil | Pokok kandungan | Prinsip desain |
|---|---|---|---|
| D1 | **QS. Al-Hujurat: 6** | Perintah *tabayyun* (meneliti) berita sebelum bertindak agar tidak mencelakakan suatu kaum karena ketidaktahuan | Verifikasi berlapis; tidak ada vonis mutlak |
| D2 | **QS. Al-Hujurat: 12** | Larangan banyak berprasangka, *tajassus* (memata-matai), dan ghibah | Tanpa pengenalan identitas; menolak permintaan "siapa orang ini"; data minimal |
| D3 | **QS. An-Nur: 11–19** (peristiwa *haditsul ifki*) | Celaan terhadap penyebar tuduhan tanpa bukti; ancaman bagi yang senang tersebarnya kekejian | Nudge menahan diri; teks untuk dibagikan hanya muncul bila tidak ditemukan indikasi |
| D4 | **QS. Al-Isra: 36** | Jangan mengikuti sesuatu yang tidak ada ilmunya | Explainability (alasan per modul); jujur saat tidak dapat menganalisis |
| D5 | **QS. An-Nisa: 58** | Menunaikan amanah kepada yang berhak | Amanah data: auto-delete, hash, penghapusan catatan |
| H1 | *"Cukuplah seseorang dianggap berdusta bila ia menceritakan semua yang ia dengar."* (HR. Muslim, Muqaddimah) **[PERLU VERIFIKASI nomor]** | Larangan menyebar tanpa verifikasi | Nudge pada verdict meragukan |
| H2 | *"Tidak masuk surga orang yang suka mengadu domba (qattat/nammam)."* (HR. Bukhari & Muslim) **[PERLU VERIFIKASI nomor]** | Larangan namimah | Fitur anti-penyebaran |
| K1 | Kaidah *al-yaqin la yuzalu bisy-syakk* (keyakinan tidak hilang oleh keraguan) | Praduga asal tidak gugur karena keraguan | τ_high tinggi: skor ragu-ragu tidak menjadi tuduhan |
| K2 | Kaidah *dar'ul mafasid muqaddam 'ala jalbil mashalih* | Menolak mudarat didahulukan | Biaya salah tuduh (c_FP) > biaya meloloskan (c_FN) |
| K3 | Kaidah *la dharar wa la dhirar* | Tidak boleh membahayakan diri dan orang lain | Rate limit; penggunaan terlarang di model card |
| F1 | **Fatwa MUI No. 24 Tahun 2017** tentang Hukum dan Pedoman Bermuamalah melalui Media Sosial | Kewajiban verifikasi informasi; larangan menyebar hoaks, fitnah, ghibah, namimah | Seluruh alur tabayyun |
| M1 | Maqashid: **Hifz al-'Irdh** (menjaga kehormatan) | Melindungi tokoh & individu dari pembunuhan karakter | Tujuan utama sistem |

## 2. Traceability Matrix: Dalil → Requirement → Kode → Test

| Dalil | Requirement | Implementasi (file / fungsi) | Bukti test |
|---|---|---|---|
| D1, D4 | R1. Verdict tiga tingkat; tidak ada label "pasti" | `core/tabayyun_engine.py::decide_verdict`, `schemas.py::Verdict` | `test_three_level_verdict`, `test_verdict_enum_has_no_absolute_values` |
| D1 | R2. Teks hasil tidak memuat vonis mutlak | `core/messages_id.py::BANNED_ABSOLUTE_PHRASES` | `test_verdict_text_never_absolute` |
| K1 | R3. Skor ragu-ragu tidak menjadi tuduhan kuat | `TabayyunEngine(tau_high=0.80)` | `test_doubt_does_not_override_presumption_of_authenticity` |
| K2 | R4. Threshold cost-sensitive (c_FP=3 > c_FN=1) | `evaluation/calibrate.py::pick_tau_high` | Hasil `calibration.json` + metrik `real_red_false_accusation_rate` |
| D4 | R5. Tidak menebak bila tidak ada sinyal | `decide_verdict(None) → TIDAK_DAPAT_DIANALISIS` | `test_no_signal_means_cannot_analyze_not_guess` |
| D4 | R6. Setiap verdict disertai alasan | `build_reasons`, `ModuleResult.explanation`, bukti visual | `test_every_verdict_has_reasons_and_nudge` |
| D4 | R7. EXIF kosong bukan bukti manipulasi | `analyzers/metadata.py` (score=None) | `test_missing_metadata_is_not_evidence` |
| D3, H1, H2 | R8. Teks bagikan hanya untuk verdict hijau | `allow_share` di Tabayyun Engine, bagian "Bagikan hasil" di `web_app.py` | `test_share_only_offered_when_no_indication`, `test_analyze_image_high_score` |
| D3, H1 | R9. Nudge menahan diri pada setiap hasil | `messages_id.py::NUDGES` | `test_every_verdict_has_reasons_and_nudge` |
| D2 | R10. Tanpa identifikasi orang | `privacy/guards.py::is_identification_request`, `IDENTIFICATION_REFUSAL` (ditolak di web sebelum media dikirim, dan di API dengan HTTP 422); deteksi wajah hanya untuk crop | `test_identification_requests_detected`, `test_identification_request_is_refused` |
| D5, M1 | R11. Persetujuan sebelum analisis | `require_consent`, API 403 | `test_consent_required`, `test_analyze_without_consent_is_rejected` |
| D5, M1 | R12. Media dihapus segera & TTL | `privacy/ttl_storage.py::hold`, `sweep_expired` | `test_media_deleted_right_after_analysis`, `..._even_when_analysis_crashes`, `test_media_deleted_after_ttl`, `test_audio_file_is_deleted_after_analysis` |
| D5 | R13. ID pengguna di-hash; log tanpa media | `anonymize_user` (HMAC), `persistence.py` | `test_user_id_is_hashed_and_stable`, `test_audit_log_never_stores_raw_user_id` |
| D5 | R14. Hak hapus data | Endpoint `/v1/forget`; riwayat web hanya ada selama sesi | `test_report_and_forget` |
| K3 | R15. Cegah penyalahgunaan massal | `RateLimiter` | `test_rate_limiter`, `test_rate_limit` |
| Al-'Adl | R16. Audit bias antar subgrup | `evaluation/bias_audit.py` | `metrics_*.json → bias_audit` |
| AI = wasilah | R17. Jalur tinjauan manusia | `/v1/report`, tombol "Minta tinjauan manusia" di web | `test_report_and_forget` |

## 3. Penggunaan yang Dilarang (model card)
- Mengidentifikasi atau melacak orang di dalam media.
- Menjadikan hasil bot sebagai "bukti" untuk menuduh seseorang di ruang publik atau di pengadilan.
- Menguji berulang-ulang untuk membuat deepfake yang lolos deteksi.

## 4. Keterbatasan yang Diakui
- Model pralatih dilatih pada data umum (mayoritas wajah/suara non-Indonesia). Performa pada konten lokal harus diukur, bukan diasumsikan.
- Generator deepfake baru dapat lolos (*domain shift*).
- Kompresi aplikasi pesan (WhatsApp, Telegram) menghapus sebagian jejak forensik.
- Deteksi C2PA hanya memeriksa keberadaan manifest, belum memvalidasi tanda tangannya.
