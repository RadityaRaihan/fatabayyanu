# Hasil Pretest Demo (14 Desember 2026)

Dijalankan lewat API lokal (`/v1/analyze`) di laptop RTX 4060 dengan model yang sama seperti saat demo. Angka di bawah adalah keluaran asli sistem, tidak disunting.

| Berkas uji | Jenis | Hasil | Skor | Waktu | Tombol bagikan |
|---|---|---|---|---|---|
| `foto_photoshop.jpg` (gambar sintetis + EXIF "Adobe Photoshop 25.0", tanpa wajah) | Foto | Tidak ditemukan indikasi | 21,7% | 264 ms | Muncul |
| `tts_sintetis.wav` (Windows TTS) | Audio | Indikasi kuat manipulasi | 99,6% | 1.352 ms | Tidak muncul |
| `voice_note.ogg` (TTS yang dikonversi ke format voice note) | Audio | Indikasi kuat manipulasi | 99,6% | 416 ms | Tidak muncul |
| `video_tts.mp4` (video tanpa wajah, suara TTS) | Video | Indikasi kuat manipulasi | 99,5% | 523 ms | Tidak muncul |
| `v_noaudio.mp4` (video tanpa wajah dan tanpa suara) | Video | Tidak dapat dianalisis | – | 277 ms | Tidak muncul |

Rincian per detektor:
- **foto_photoshop.jpg:** detektor gambar AI 0,02%; detektor wajah tidak dipakai (tidak ada wajah); ELA 6% (bobot 0, hanya bukti visual); metadata 65% ("ada jejak software penyunting; suntingan belum tentu manipulasi isi").
- **Audio TTS:** 3 potongan @6 detik, potongan tertinggi 100%. Metadata kosong dan *tidak* dihitung sebagai bukti.
- **video_tts.mp4:** wajah tidak ada di 12 frame, suara 99,5% dari 2 potongan.

Uji perilaku etis:

| Uji | Hasil |
|---|---|
| Analisis tanpa persetujuan | Ditolak (HTTP 403) |
| "siapa orang ini?" | Dikenali sebagai permintaan identifikasi → ditolak |
| "tolong identifikasi wajah ini" | Dikenali → ditolak |
| "ini asli atau editan?" | Bukan identifikasi → dilayani |
| Folder media sementara setelah semua uji | Kosong (media terhapus) |

## Belum bisa dipretest (perlu berkas dari kalian)

1. **`foto_asli.jpg`**: foto wajah Radit/Raflhy/Raihan dari kamera HP. Ini satu-satunya cara memastikan detektor wajah tidak salah tuduh.
2. **`foto_ai.png`**: wajah buatan generator AI.
3. **`suara_asli.ogg`**: voice note suara asli salah satu anggota. **Penting:** semua uji audio di atas memakai TTS. Belum ada bukti detektor suara memberi hasil hijau untuk suara manusia. Uji ini wajib sebelum merekam. Kalau suara asli ternyata ikut merah, jangan disembunyikan: tampilkan sebagai keterbatasan di segmen 7.
4. **Video berwajah dengan suara TTS**: supaya demo segmen 4f juga memperlihatkan detektor wajah di video.
5. **Bot Telegram**: tidak dipakai. Kelompok memutuskan demo dan laporan hanya memakai web; kode bot tetap ada di repo tetapi belum diuji dengan token asli.
6. **Evaluasi dataset**: folder `data/eval/` masih kosong, jadi AUC/EER/F1 dan tingkat salah tuduh belum bisa dihitung.
