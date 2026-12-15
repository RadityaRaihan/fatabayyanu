# Uji derau latar pada detektor audio (15 Desember 2026)

- `cek_vn.py <berkas...>`: skor detektor per potongan 6 detik dan ukuran audio (lantai derau, porsi hening, rolloff).
- `uji_noise.py <berkas...>`: skor ulang setelah ditambah derau Gaussian −60/−50/−40/−30 dB, setelah hening dibuang, dan setelah volume diturunkan.

Jalankan dari akar repo: `.venv\Scripts\python.exe evaluation\uji_derau\uji_noise.py <berkas>`.

Hasilnya ada di Tabel V laporan. Tiga voice note asli anggota tim **tidak disertakan** di repo demi privasi.
TTS buatan tim dan sampel ASVspoof (`data/eval/test/audio/fake/LA_E_1027204, 1100866, 1126538, 1141956`) dapat dipakai untuk mengulang uji.

Temuan: derau −60 dB mengubah dua rekaman asli yang bersih dari skor 0,99 menjadi 0,004. Derau −40 dB meloloskan TTS dan 3 dari 4 sampel palsu.
Kesimpulan: detektor audio pralatih kemungkinan menilai kebersihan latar, bukan ciri sintesis suara.
