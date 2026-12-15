# Hasil Evaluasi (15 Desember 2026)

Semua angka di laporan berasal dari berkas di folder ini.

- **Citra:** Tiny-GenImage (`TheKernel01/Tiny-GenImage`, berkas `validation-00000-of-00004.parquet`, CC BY-NC-SA 4.0). Disimpan ulang sebagai JPEG kualitas 95.
- **Audio:** ASVspoof 2019 LA (`SpeechAntiSpoofingBenchmarks/ASVspoof2019_LA`, berkas `test-00000-of-00009.parquet`, ODC-By).
- Subset acak (seed 2026): val 200 asli + 200 palsu, test 200 asli + 200 palsu per modalitas, tanpa tumpang tindih. Daftar berkas: `manifest_subset.csv`.
- `metrics_test_*.json` memakai ambang aplikasi (T = 1, τ = 0,35/0,80). `*_whatsapp` = setelah simulasi kompresi WhatsApp.
- `calibration_kandidat.json` = hasil kalibrasi pada val gabungan (T = 12,49, τ = 0,32/0,54). **Sengaja tidak dinamai `calibration.json`** agar tidak dipakai aplikasi, karena membuat hampir semua hasil menjadi "meragukan". Dampaknya ada di `metrics_test_kalibrasi_kandidat.json`.
