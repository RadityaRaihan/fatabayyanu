# Naskah Video Demo Fatabayyanu (target 9 menit, batas 7–10 menit)

**Mata kuliah:** ICT dan Islam, Topik C (Deteksi Deepfake & Media Manipulasi Berbasis Tabayyun)
**Kelompok:** Radit, Raflhy, Raihan
**Format:** 1920×1080 (1080p), 30 fps, MP4. Rekam layar dengan OBS Studio.
**Penanda:** teks bertanda `[ISI …]` wajib diganti dengan data asli kalian. Jangan mengarang angka (aturan 7.1).

### Pembagian peran

| Anggota | Bagian yang dibawakan | Durasi bicara | Saat tidak bicara |
|---|---|---|---|
| **Radit** | Pembuka, masalah & landasan syariah, evaluasi, penutup | ±3:05 | Operator layar segmen 5 (Telegram) |
| **Raflhy** | Arsitektur, demo web (foto & metadata) | ±3:20 | Operator layar segmen 4f–4g dan slide segmen 6 |
| **Raihan** | Demo web (audio, video, tindak lanjut), demo Telegram, integrasi etika | ±2:50 | Operator layar segmen 4a–4e |

Tips: yang bicara tidak perlu sekaligus mengoperasikan layar, supaya narasi lancar. Rekam per segmen, lalu gabungkan. Lebih mudah diulang kalau ada yang salah.

---

## A. Persiapan sebelum merekam (±30 menit)

### 1. Siapkan media uji buatan sendiri

Jangan menyebarkan ulang hoaks yang menyerang kehormatan orang sungguhan. Ini sejalan dengan Hifz al-Irdh dan bisa ditanyakan dosen.

| Berkas | Cara membuat | Hasil yang diharapkan (pastikan dulu sebelum merekam) |
|---|---|---|
| `foto_asli.jpg` | Foto wajah anggota kelompok dengan kamera HP (wajah besar, terang) | Hijau, "tidak ditemukan indikasi" |
| `foto_ai.png` | Wajah buatan generator AI (misalnya dari layanan text-to-image), dengan prompt kalian sendiri | Kuning atau merah |
| `foto_edit.jpg` | `foto_asli.jpg` disunting di Photoshop/GIMP lalu diekspor | Metadata menampilkan software penyunting |
| `suara_tts.wav` | Suara sintetis (misalnya Windows TTS atau layanan TTS lain) | Merah (uji kami: indikasi kuat) |
| `suara_asli.ogg` | Voice note asli salah satu anggota | Hijau atau kuning |
| `video_tts.mp4` | Video yang suaranya TTS | Merah (uji kami: indikasi kuat) |

> Jalankan semua berkas sekali sebelum merekam dan catat hasil aslinya. Kalau hasilnya berbeda dari kolom di atas, **pakai hasil yang muncul** dan ubah narasinya. Jangan menyunting hasil di layar.

### 2. Nyalakan sistem (3 terminal, dari folder `fatabayyanu`)

```powershell
.\.venv\Scripts\python.exe -m fatabayyanu.api
```

```powershell
.\.venv\Scripts\streamlit.exe run src\fatabayyanu\channels\web_app.py --server.port 8502
```

```powershell
.\.venv\Scripts\python.exe -m fatabayyanu.channels.telegram_bot
```

Tunggu sampai baris status di web menampilkan empat titik hijau: Server siap, Detektor wajah, Detektor gambar AI, Detektor suara. Lakukan satu analisis pemanasan supaya waktu proses di video cepat.

### 3. Pengaturan layar

- Browser zoom 110–125% supaya teks terbaca di video. Tutup tab dan notifikasi lain.
- Telegram Desktop di sisi kanan layar, atau rekam HP dengan scrcpy.
- Buka diagram arsitektur dari README atau laporan dalam bentuk gambar.
- Siapkan 6–8 slide sederhana untuk segmen 1, 2, 3, 7, dan 8 (judul, masalah, ayat, arsitektur, etika, evaluasi, penutup).

---

## B. Naskah

### Segmen 1: Pembuka (0:00–0:40) · Slide judul · **Radit**

> Assalamu'alaikum warahmatullahi wabarakatuh. Kami kelompok [ISI nomor] dari mata kuliah ICT dan Islam. Saya Radit, bersama Raflhy dan Raihan.
> Kami membangun **Fatabayyanu**, sistem pendeteksi deepfake dan media manipulasi berbasis prinsip tabayyun. Sistem ini tersedia dalam dua kanal: aplikasi web dan bot Telegram.

*Visual:* slide judul, wordmark Fatabayyanu, nama dan NIM: Radit [ISI NIM], Raflhy [ISI NIM], Raihan [ISI NIM].

---

### Segmen 2: Masalah dan landasan syariah (0:40–1:50) · Slide · **Radit**

> Hari ini foto, suara, dan video palsu bisa dibuat dalam hitungan menit. [ISI satu data atau kasus nyata dari laporan, lengkap dengan sumbernya.] Di grup WhatsApp keluarga, kabar seperti ini sering diteruskan sebelum ada yang memeriksanya.

*Visual:* tampilkan teks Arab QS. Al-Hujurat: 6 (ambil dari mushaf atau Quran Kemenag, bukan ketikan ulang).

> Al-Qur'an sudah memberi pedomannya dalam QS. Al-Hujurat ayat 6: bila datang kepadamu orang fasik membawa berita, maka *fatabayyanu*, telitilah kebenarannya, agar kamu tidak menimpakan musibah kepada suatu kaum karena kebodohan.
> Kata *fatabayyanu* inilah yang menjadi nama sistem kami.
> Dalam maqashid syariah, deepfake terutama mengancam **hifz al-'irdh**, penjagaan kehormatan. Satu video palsu bisa menghancurkan nama baik seseorang. Karena itu, tujuan sistem ini bukan menghakimi, tetapi membantu orang **menahan diri dan memeriksa** sebelum menyebarkan.
> Raflhy akan menjelaskan cara kerja sistemnya.

---

### Segmen 3: Arsitektur singkat (1:50–2:50) · Diagram · **Raflhy**

> Pengguna mengirim media lewat web atau Telegram ke satu API berbasis FastAPI. API mengenali jenis berkas dari isinya, lalu menjalankan detektor yang sesuai:
> - detektor wajah deepfake dan detektor gambar buatan AI untuk foto,
> - detektor suara sintetis berbasis wav2vec2 untuk audio,
> - untuk video, 12 cuplikan gambar diambil lalu diperiksa, dan jalur suaranya ikut diperiksa,
> - ditambah pemeriksaan metadata berkas.
>
> Semua nilai digabung di **Tabayyun Engine**. Hasilnya tidak berupa vonis "asli" atau "palsu", tetapi tiga tingkat: indikasi kuat, meragukan, atau tidak ditemukan indikasi. Ambang batasnya diatur supaya **menuduh media asli sebagai palsu dihitung tiga kali lebih berat** daripada meloloskan media palsu. Ini terjemahan teknis dari larangan su'uzhan dan buhtan.
> Setelah dianalisis, media dihapus otomatis.

*Visual:* diagram arsitektur. Sorot kotak Tabayyun Engine saat menyebut tiga tingkat.

---

### Segmen 4: Demo web (2:50–5:50) · Layar browser

**Raflhy** membawakan 4a–4e (operator layar: Raihan). **Raihan** membawakan 4f–4g (operator layar: Raflhy).

**4a. Halaman awal (2:50–3:10)**
> Ini aplikasi webnya. Di kanan atas ada lafaz *fatabayyanu*. Baris hijau menunjukkan semua detektor siap. Halamannya terdiri dari tiga langkah: pilih media, tulis klaim, dan setujui penggunaan data.

*Aksi:* arahkan kursor ke baris status, lalu ke tiga langkah.

**4b. Persetujuan (3:10–3:30)**
> Sistem tidak akan menganalisis tanpa persetujuan. Kalau dibuka, terlihat apa yang terjadi pada media: dianalisis di memori dan dihapus otomatis, tanpa pengenalan wajah.

*Aksi:* unggah `foto_asli.jpg` dan perlihatkan tombol "Periksa media" yang masih nonaktif. Buka expander "Apa yang terjadi pada media saya?", lalu centang persetujuan.

**4c. Foto asli → hijau (3:30–4:10)**
> Kita mulai dengan foto asli anggota kami. Hasilnya [ISI hasil asli, misalnya "tidak ditemukan indikasi manipulasi"].
> Perhatikan bahasanya: sistem tidak berkata "foto ini asli 100%". Ia berkata *tidak menemukan* tanda manipulasi, dan mengingatkan bahwa media asli pun bisa dipakai dengan narasi yang menyesatkan.
> Di bawah ada **sanad pemeriksaan**: setiap detektor ditampilkan satu per satu dengan alasannya, seperti rantai periwayat yang diuji sebelum sebuah kabar diterima.

*Aksi:* tunjuk segel bintang delapan, kalimat hasil, skala, lalu gulir ke sanad.

**4d. Foto AI → kuning atau merah (4:10–4:50)**
> Sekarang wajah buatan AI. [ISI hasil asli dan skor.] Detektor gambar AI memberi sinyal tinggi. Di tab **Bukti visual** terlihat peta Error Level Analysis sebagai bukti pendukung.
> Ketika hasilnya merah, sistem menampilkan ajakan untuk tidak menyebarkan dulu, dan tidak ada tombol "bagikan". Ini penerapan larangan namimah: kabar yang belum jelas tidak ikut diteruskan.

*Aksi:* buka tab Bukti visual, lalu tab Metadata berkas.

**4e. Metadata foto suntingan (4:50–5:10)**
> Untuk foto yang disunting, tab **Metadata berkas** menunjukkan software yang dipakai, yaitu Adobe Photoshop. Sistem mencatatnya sebagai *jejak penyuntingan*, bukan bukti manipulasi, karena menyunting kecerahan pun meninggalkan jejak yang sama. Hasil akhirnya tetap hijau (pretest: skor 22%). Catatan penting: tidak adanya metadata *tidak* kami anggap bukti apa pun, karena WhatsApp memang menghapus metadata.

**4f. Audio dan video (5:10–5:40) · Raihan**
> Terima kasih, Raflhy. Sekarang media selain foto. Untuk suara, kami mengunggah rekaman TTS. Hasilnya **indikasi kuat manipulasi**, skor 99,6%, diproses sekitar 1,4 detik. Spektrogram suara ditampilkan sebagai bukti.
> Video juga bisa: 12 cuplikan wajah diperiksa, dan jalur suaranya dianalisis terpisah. Video ini wajahnya tidak terdeteksi, tetapi suaranya sintetis, sehingga hasilnya tetap **indikasi kuat**, skor 99,5%. Sistem juga jujur menyatakan bahwa modul wajah tidak dipakai.

*Aksi:* unggah `suara_tts.wav`, tunjukkan hasil dan spektrogram, lalu unggah `video_tts.mp4`.

**4g. Tindak lanjut (5:40–5:50)**
> Pengguna bisa menelusuri sumber, mengunduh laporan, dan **meminta tinjauan manusia** kalau merasa hasilnya keliru. AI di sini hanya alat bantu; keputusan akhir tetap pada manusia.

*Aksi:* buka tab Telusuri sumber, lalu tab Simpan & tindak lanjut. Klik "Unduh laporan (Markdown)" dan "Minta tinjauan manusia". Sekilas buka tab **Riwayat sesi ini**.

---

### Segmen 5: Demo bot Telegram (5:50–7:10) · Layar Telegram · **Raihan** (operator layar: Radit)


**5a. /start dan persetujuan (5:50–6:10)**
> Kanal kedua adalah bot Telegram. Saat /start, bot menjelaskan cara kerja dan kebijakan privasinya, lalu meminta persetujuan. Tanpa menekan "Saya setuju", media tidak akan diproses.

*Aksi:* ketik `/start`, lalu tekan ✅ Saya setuju.

**5b. Kirim media (6:10–6:40)**
> Kita teruskan voice note sintetis tadi seperti orang meneruskan pesan di grup. Hasilnya **indikasi kuat manipulasi** [ISI cek ulang di Telegram; pretest lewat API: skor 99,6%]. Bot membalas dengan tingkat indikasi, alasan, metadata, dan tombol tautan cek fakta. Tidak ada tombol bagikan karena hasilnya merah.
> Kalau yang dikirim foto asli dan hasilnya hijau, barulah tombol **Bagikan hasil pemeriksaan** muncul.

*Aksi:* kirim `suara_tts.wav` atau `.ogg`, tunggu balasan, tunjuk tombol. Lalu kirim `foto_asli.jpg` dan tunjuk tombol 📤.

**5c. Menolak identifikasi (6:40–6:55)**
> Kalau pengguna bertanya "siapa orang ini?", bot menolak dengan santun. Kami tidak membangun pengenalan wajah, karena itu termasuk tajassus, mencari-cari aib orang, yang dilarang di ayat 12 surat yang sama.

*Aksi:* ketik `siapa orang ini?` dan tunjukkan balasan penolakan.

**5d. Hak untuk dilupakan (6:55–7:10)**
> Terakhir, /hapus_data menghapus seluruh catatan analisis milik pengguna.

*Aksi:* ketik `/hapus_data` dan tunjukkan balasannya. Bisa juga tampilkan `/tabayyun` sekilas.

---

### Segmen 6: Integrasi etika (7:10–8:00) · Slide matriks · **Raihan** (operator slide: Raflhy)

> Kami memetakan setiap prinsip syariah ke kode yang bisa diuji. Ringkasnya:
> - **Tabayyun (Al-Hujurat 6):** tiga tingkat hasil, selalu disertai alasan dan jalan menelusuri sumber.
> - **Larangan su'uzhan dan buhtan:** tidak ada kalimat vonis mutlak, dan ini dijaga oleh unit test. Salah tuduh diberi bobot biaya tiga kali.
> - **Larangan tajassus:** tanpa pengenalan wajah, dan permintaan identifikasi ditolak.
> - **Hifz al-'irdh dan amanah data:** persetujuan wajib, media dihapus otomatis, ID pengguna disimpan dalam bentuk hash, serta ada fitur hapus data.
> - **Larangan namimah:** tombol bagikan hanya muncul bila tidak ditemukan indikasi.
>
> Matriks lengkapnya ada di berkas ETHICS.md di repositori. Semua dalil di laporan sudah kami verifikasi dengan [ISI sumber verifikasi, misalnya Quran Kemenag dan kitab rujukan].

*Visual:* tabel ringkas prinsip → fitur → test. Bisa juga tampilkan potongan ETHICS.md.

---

### Segmen 7: Evaluasi dan keterbatasan (8:00–8:45) · Slide/grafik · **Radit**

> Kami menguji sistem pada [ISI nama dataset dan jumlah sampel]. Hasilnya: [ISI AUC/EER/F1 per modalitas dari `evaluation/results/`]. Tingkat salah tuduh media asli sebagai indikasi kuat sebesar [ISI].
> Setelah media dikompres seperti di WhatsApp, performanya [ISI hasil uji robustness].
> Kode kami diuji dengan 78 unit dan integration test, dengan cakupan 90%.
>
> Keterbatasannya: detektor bisa tertinggal oleh teknik deepfake baru; tangkapan layar atau wajah yang terlalu kecil tidak bisa dinilai dengan baik; dan sistem ini tidak memeriksa kebenaran narasi. Karena itu hasilnya selalu disebut *indikasi*, bukan vonis.

*Visual:* grafik ROC dan confusion matrix dari `evaluation/results/`. Jika evaluasi belum dijalankan, **hapus kalimat angka**. Jangan menampilkan grafik kosong atau angka karangan.

---

### Segmen 8: Penutup (8:45–9:15) · Slide · **Radit**

> Kode sumber, cara instalasi, dokumentasi API, dan deklarasi penggunaan AI tersedia di GitHub: [ISI URL repo].
> Teknologi bisa memalsukan apa saja, tetapi perintah *fatabayyanu* tetap relevan: periksa dulu, baru sebarkan.
> Terima kasih. Wassalamu'alaikum warahmatullahi wabarakatuh.

*Visual:* URL repo, kode QR, dan nama anggota. Sebaiknya ketiga anggota tampil di kamera untuk salam penutup (±5 detik).

---

## C. Ringkasan durasi

| Segmen | Waktu | Durasi | Narator |
|---|---|---|---|
| 1 Pembuka | 0:00–0:40 | 0:40 | Radit |
| 2 Masalah & syariah | 0:40–1:50 | 1:10 | Radit |
| 3 Arsitektur | 1:50–2:50 | 1:00 | Raflhy |
| 4a–4e Demo web (foto) | 2:50–5:10 | 2:20 | Raflhy |
| 4f–4g Demo web (audio, video) | 5:10–5:50 | 0:40 | Raihan |
| 5 Demo Telegram | 5:50–7:10 | 1:20 | Raihan |
| 6 Etika | 7:10–8:00 | 0:50 | Raihan |
| 7 Evaluasi | 8:00–8:45 | 0:45 | Radit |
| 8 Penutup | 8:45–9:15 | 0:30 | Radit |
| **Total** | | **±9:15** |

Cadangan ±45 detik sebelum batas 10 menit. Jika durasi lebih, potong 4e (metadata) atau 5d (hapus data). Jika kurang dari 7 menit, tambahkan demo `suara_asli.ogg` di segmen 4f.

## D. Checklist sebelum unggah

- [ ] Resolusi 1080p, suara jelas tanpa gema, dan tidak ada notifikasi pribadi atau token bot di layar.
- [ ] Semua hasil di video adalah hasil asli, tanpa suntingan angka.
- [ ] Semua `[ISI …]` sudah diganti; kalimat angka evaluasi dihapus bila belum ada datanya.
- [ ] Teks ayat diambil dari sumber resmi dan sama dengan yang ada di laporan.
- [ ] Wajah di media uji adalah Radit, Raflhy, atau Raihan (sudah setuju) atau wajah buatan AI.
- [ ] Ketiga anggota terdengar dengan porsi yang seimbang (nilai presentasi biasanya melihat kontribusi tiap anggota).
- [ ] Penyebutan penggunaan AI dalam pengerjaan sesuai `TRANSPARENCY_DECLARATION.md`.
- [ ] Durasi 7–10 menit.
