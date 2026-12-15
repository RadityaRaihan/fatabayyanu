# Naskah Demo Aplikasi Fatabayyanu (versi singkat, ±4 menit)

Dipakai untuk bagian demo di video. Kalimat di dalam kotak kutipan adalah yang diucapkan; baris **Klik** adalah yang dilakukan di layar.
Angka hasil diambil dari pretest asli (`docs/pretest_demo.md`). Kalau saat rekaman angkanya sedikit berbeda, ucapkan angka yang muncul di layar.

**Siapkan dulu:**
- Buka https://fatabayyanu.streamlit.app/ beberapa menit sebelum merekam, tunggu sampai muncul "Server siap".
- Berkas: `foto_photoshop.jpg`, `tts_sintetis.wav`, `video_tts.mp4` (dan `foto_asli.jpg` kalau sudah dipretest).

---

## 1. Buka aplikasi (±20 detik) · Raflhy

> Ini Fatabayyanu, aplikasi untuk memeriksa foto, suara, dan video sebelum kita sebarkan. Aplikasinya bisa dibuka siapa saja di fatabayyanu.streamlit.app.
> Titik hijau di atas artinya semua detektor siap.

**Klik:** arahkan kursor ke baris titik hijau.

## 2. Tiga langkah (±30 detik) · Raflhy

> Caranya cuma tiga langkah: pilih media, tulis klaim yang menyertainya, lalu setujui penggunaan data.
> Tanpa persetujuan, tombol periksa tidak bisa ditekan. Media hanya dianalisis lalu dihapus otomatis.

**Klik:** unggah `foto_photoshop.jpg` → tunjuk tombol "Periksa media" yang masih abu-abu → buka "Apa yang terjadi pada media saya?" → centang persetujuan.

## 3. Foto (±50 detik) · Raflhy

> Foto ini pernah disunting dengan Photoshop. Hasilnya: **tidak ditemukan indikasi manipulasi**, skor sekitar 22 persen.
> Di tab Metadata terlihat jejak Photoshop. Sistem mencatatnya sebagai jejak suntingan, bukan bukti palsu, karena mengatur kecerahan pun meninggalkan jejak yang sama.
> Perhatikan juga, sistem tidak bilang "foto ini 100 persen asli". Ia hanya bilang tidak menemukan tanda manipulasi.

**Klik:** klik "Periksa media" → tunjuk hasil hijau → buka tab Metadata.

*(Kalau `foto_asli.jpg` sudah dipretest, boleh pakai foto itu: "Ini foto asli anggota kami, hasilnya [ISI]".)*

## 4. Suara palsu (±40 detik) · Raihan

> Sekarang rekaman suara buatan mesin. Hasilnya **indikasi kuat manipulasi**, skor 99,6 persen.
> Kalau hasilnya merah, aplikasi tidak menyediakan teks untuk dibagikan. Kita justru diajak menahan diri dulu, sesuai perintah tabayyun di QS. Al-Hujurat ayat 6. Teks bagikan hanya muncul kalau hasilnya hijau, seperti foto tadi.

**Klik:** unggah `tts_sintetis.wav` → centang persetujuan → periksa → tunjuk hasil merah, spektrogram, dan bagian "Bagikan hasil" yang tidak memberi teks.

## 5. Video (±30 detik) · Raihan

> Video juga bisa. Sistem memeriksa cuplikan gambar dan suaranya. Video ini suaranya buatan mesin, jadi hasilnya **indikasi kuat manipulasi**, skor 99,5 persen.

**Klik:** unggah `video_tts.mp4` → periksa → tunjuk hasil.

## 6. Menolak identifikasi wajah (±30 detik) · Raihan

> Bagaimana kalau ada yang ingin tahu siapa orang di dalam foto? Kita coba tulis "siapa orang ini?" di kolom klaim.
> Aplikasi menolak dengan santun, dan medianya tidak dikirim ke server sama sekali. Kami sengaja tidak membuat fitur pengenalan wajah, karena itu termasuk tajassus, memata-matai orang, yang dilarang di QS. Al-Hujurat ayat 12.

**Klik:** unggah foto apa saja → tulis `siapa orang ini?` di kolom klaim → centang persetujuan → periksa → tunjuk pesan penolakan.

## 7. Penutup demo (±20 detik) · Raihan

> Jadi Fatabayyanu tidak memutuskan benar atau salah. Ia membantu kita bertabayyun: memeriksa dulu, baru menyebarkan.

---

**Total ±4 menit.** Seluruh demo memakai web saja. Kalau video keseluruhan harus 7–10 menit, gabungkan dengan pembuka, landasan syariah, dan penutup di `docs/naskah_video_demo.md`.
