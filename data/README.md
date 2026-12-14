# Data Evaluasi

Dataset **tidak di-commit** (ukuran besar & lisensi). Susun seperti ini:

```
data/eval/val/image/real/*.jpg     data/eval/test/image/real/*.jpg
data/eval/val/image/fake/*.jpg     data/eval/test/image/fake/*.jpg
data/eval/val/audio/real/*.wav     data/eval/test/audio/real/*.wav
data/eval/val/audio/fake/*.wav     data/eval/test/audio/fake/*.wav
data/eval/test/video/real/*.mp4    data/eval/test/video/fake/*.mp4
data/eval/test/subgroups.csv       (opsional: file,subgroup)
```

Saran sumber (cek lisensi & syarat akses masing-masing sebelum dipakai):
- **Citra wajah:** subset FaceForensics++ / Celeb-DF (perlu formulir akses) atau dataset real-vs-fake faces di Kaggle.
- **Gambar buatan AI:** dataset real vs AI-generated di Kaggle/Hugging Face.
- **Audio:** ASVspoof 2019 LA, WaveFake, atau In-the-Wild (Müller et al., 2022). Catatan: model audio default dilatih pada In-the-Wild, jadi evaluasi pada dataset itu bukan uji generalisasi.
- **Video:** subset Celeb-DF v2 / DFDC.

Jangan memakai wajah atau suara tokoh nyata untuk membuat sampel deepfake sendiri. Jika membuat sampel lokal, gunakan wajah/suara anggota tim dengan persetujuan tertulis.
