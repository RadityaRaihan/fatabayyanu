# Naskah Presentasi Fatabayyanu (±12 menit)

Naskah ini kata-kata yang langsung diucapkan. Tidak perlu dihafal persis; yang penting angka dan dalilnya tidak diubah.

| Pembicara | Bagian | Durasi |
|---|---|---|
| **Radit** | Pembuka, latar belakang, rumusan masalah, hubungan dengan QS. Al-Hujurat | ±4 menit |
| **Raflhy** | Fitur aplikasi dan demo langsung | ±4 menit |
| **Raihan** | Cara membuat, model pralatih, dataset, hasil, keterbatasan, penutup | ±4 menit |

Siapkan sebelum mulai: buka https://fatabayyanu.streamlit.app sampai muncul **"Server siap"**, lalu siapkan tiga berkas demo: foto suntingan Photoshop, voice note suara TTS, dan video bersuara TTS.

---

## BAGIAN 1 · RADIT

### Pembuka

> Assalamu'alaikum warahmatullahi wabarakatuh.
>
> Kami dari kelompok Topik C: Radit, Raflhy, dan Raihan. Hari ini kami mempresentasikan **Fatabayyanu**, aplikasi web untuk memeriksa apakah sebuah foto, rekaman suara, atau video kemungkinan hasil rekayasa atau buatan AI.
>
> Namanya diambil dari QS. Al-Hujurat ayat 6, *fatabayyanu*, yang artinya "maka telitilah kebenarannya". Slogan kami: **periksa dulu, baru sebarkan.**

### Latar belakang

> Sekarang membuat foto, suara, dan video palsu itu sudah sangat mudah. Dengan AI, wajah orang bisa ditempel ke video lain, dan suara seseorang bisa ditiru hanya dari beberapa detik rekaman. Ini yang disebut *deepfake*.
>
> Ini bukan cerita di luar negeri. Pada Januari 2025, Bareskrim Polri menangkap pelaku penipuan yang memakai video *deepfake* Presiden Prabowo untuk menawarkan bantuan uang palsu. Pada November 2025, beredar video buatan AI yang mencatut Ustaz Ujang Bustomi dalam modus bagi-bagi uang. Video ini dibantah oleh TurnBackHoax dari Mafindo.
>
> Di Indonesia, media seperti ini paling banyak beredar lewat WhatsApp: diteruskan dari grup ke grup, tanpa sumber, tanpa konteks. Yang paling dirugikan adalah orang yang wajah atau suaranya dipakai. Kehormatannya bisa rusak dalam hitungan jam.
>
> Masalahnya, masyarakat umum tidak punya alat yang mudah untuk mengecek. Alat pendeteksi yang ada biasanya berbahasa Inggris, berbayar, atau hanya memberi jawaban "asli" atau "palsu" tanpa penjelasan.

### Rumusan masalah

> Dari situ, rumusan masalah kami ada tiga:
>
> **Pertama**, bagaimana membangun sistem pemeriksa foto, suara, dan video yang bisa diakses masyarakat secara terbuka lewat web.
>
> **Kedua**, bagaimana menerjemahkan prinsip *tabayyun* dan perlindungan kehormatan, atau *Hifz al-'Irdh*, menjadi aturan yang jelas di dalam program dan bisa diuji.
>
> **Ketiga**, seberapa baik kinerja sistem ini, terutama dalam menekan kesalahan menuduh media asli sebagai palsu.

### Hubungan dengan QS. Al-Hujurat

> Dasar utama kami adalah QS. Al-Hujurat ayat 6:
>
> *Yā ayyuhal-ladzīna āmanū in jā'akum fāsiqum bi naba'in fa tabayyanū an tuṣībū qaumam bi jahālatin fa tuṣbiḥū 'alā mā fa'altum nādimīn.*
>
> Artinya: "Wahai orang-orang yang beriman, jika seorang fasik datang kepadamu membawa berita penting, maka telitilah kebenarannya agar kamu tidak mencelakakan suatu kaum karena ketidaktahuan(-mu) yang berakibat kamu menyesali perbuatanmu itu."
>
> Dari ayat ini kami ambil tiga pelajaran yang langsung jadi aturan di aplikasi:
>
> **Satu**, berita harus diperiksa sebelum ditindaklanjuti. Maka aplikasi ini menyediakan alat periksanya.
>
> **Dua**, tujuannya *agar tidak mencelakakan suatu kaum*. Maka menuduh media asli sebagai palsu kami anggap kesalahan yang lebih berat daripada gagal mendeteksi. Sistem baru berani memberi tanda merah kalau skornya sangat tinggi.
>
> **Tiga**, ada ancaman *penyesalan*. Maka sistem tidak boleh sok yakin. Hasilnya tidak pernah "pasti palsu", tetapi tiga tingkat: **tidak ditemukan indikasi**, **meragukan**, dan **indikasi kuat manipulasi**.
>
> Ayat 12 di surat yang sama melarang *tajassus*, yaitu memata-matai. Karena itu aplikasi kami **menolak** pertanyaan seperti "siapa orang ini?". Kami tidak mengenali wajah dan tidak melacak orang.
>
> Kami juga memegang hadis riwayat Muslim dalam Muqaddimah Sahih Muslim nomor 5: "Cukuplah seseorang dianggap berdusta apabila ia menceritakan setiap yang ia dengar." Karena itu, kalau hasilnya merah, aplikasi mengingatkan pengguna untuk tidak meneruskan media itu.
>
> Selanjutnya Raflhy akan menunjukkan aplikasinya secara langsung.

---

## BAGIAN 2 · RAFLHY

### Fitur

> Terima kasih, Radit. Ini aplikasi Fatabayyanu, bisa dibuka siapa saja di **fatabayyanu.streamlit.app**, tanpa daftar dan tanpa login.
>
> Fiturnya:
>
> 1. **Memeriksa tiga jenis media**: foto, rekaman suara termasuk voice note WhatsApp, dan video.
> 2. **Hasil tiga tingkat** dengan warna: hijau, kuning, dan merah, beserta skornya.
> 3. **Sanad pemeriksaan**: seperti rantai periwayatan hadis, setiap detektor ditampilkan satu per satu, jadi pengguna tahu bagian mana yang menemukan tanda manipulasi.
> 4. **Tautan cek fakta** ke TurnBackHoax, CekFakta, dan Google Fact Check, supaya pengguna tetap menelusuri sumbernya.
> 5. **Pengingat untuk tidak menyebarkan** kalau hasilnya meragukan atau merah. Tombol "Bagikan hasil" hanya muncul kalau hasilnya hijau.
> 6. **Privasi**: pengguna harus setuju dulu, media dihapus otomatis setelah dianalisis, dan identitas pengguna disamarkan.
> 7. **Minta tinjauan manusia**, kalau pengguna merasa hasilnya salah.

### Demo

*Aksi: tunjukkan halaman awal.*

> Caranya tiga langkah: pilih media, tulis klaim yang menyertainya kalau ada, lalu centang persetujuan dan klik **Periksa media**.

**Demo 1: foto suntingan**

*Aksi: unggah foto suntingan Photoshop, centang persetujuan, klik Periksa media.*

> Ini foto yang pernah disunting di Photoshop. Hasilnya **tidak ditemukan indikasi**, skornya sekitar 22 persen. Tapi lihat di sanad pemeriksaan: sistem mencatat bahwa metadata foto ini menyebut Adobe Photoshop.
>
> Ini sengaja. Disunting belum tentu palsu, karena orang biasa juga memotong atau mencerahkan foto. Jadi jejak suntingan ditampilkan sebagai catatan, bukan dijadikan tuduhan.

**Demo 2: suara buatan AI**

*Aksi: unggah voice note TTS, periksa.*

> Sekarang voice note. Suara ini kami buat dengan *text-to-speech*, jadi memang suara mesin. Hasilnya **indikasi kuat manipulasi**, skornya hampir 100 persen.
>
> Di bawahnya muncul pengingat: "Mohon tahan untuk tidak meneruskan media ini," dengan rujukan QS. Al-Hujurat ayat 6.

**Demo 3: video**

*Aksi: unggah video bersuara TTS, periksa.*

> Untuk video, sistem mengambil 12 potongan gambar dan suaranya, lalu memeriksa keduanya. Video ini suaranya buatan AI, jadi hasilnya juga **indikasi kuat**, sekitar 99,5 persen.

**Demo 4: menolak identifikasi**

*Aksi: unggah foto mana saja, tulis di kolom klaim: "siapa orang ini?", klik Periksa media.*

> Terakhir, kalau kita bertanya "siapa orang ini?", aplikasi **menolak**. Ini penerapan larangan *tajassus* di QS. Al-Hujurat ayat 12.
>
> Selanjutnya Raihan akan menjelaskan bagaimana aplikasi ini dibuat.

---

## BAGIAN 3 · RAIHAN

### Cara membuat

> Terima kasih, Raflhy. Aplikasi ini kami buat dengan bahasa **Python**. Bagian tampilannya memakai **Streamlit**, bagian server atau API memakai **FastAPI**, dan modelnya dijalankan dengan **PyTorch** dan library **Hugging Face Transformers**.
>
> Alurnya begini: pengguna mengunggah media di web, lalu web mengirimnya ke API. API mengecek dulu persetujuan pengguna dan batas jumlah permintaan. Setelah itu media diperiksa oleh beberapa detektor. Hasilnya digabung oleh bagian yang kami sebut **Tabayyun Engine**, yang memutuskan hijau, kuning, atau merah. Terakhir, medianya dihapus.

### Model pralatih

> Kami **tidak melatih model dari nol**, karena itu butuh data jutaan contoh dan komputer yang sangat besar. Kami memakai **model pralatih** (*pretrained model*), yaitu model yang sudah dilatih orang lain dan dibagikan terbuka di Hugging Face.
>
> Ada tiga model deep learning yang kami pakai:
>
> 1. **Deep-Fake-Detector-v2**, model *Vision Transformer*, untuk menilai apakah sebuah wajah hasil tukar wajah atau *face-swap*.
> 2. **sdxl-detector**, untuk menilai apakah seluruh gambar dibuat oleh AI seperti Stable Diffusion atau Midjourney.
> 3. **wav2vec2 deepfake**, untuk menilai apakah suara hasil kloning atau *text-to-speech*.
>
> Selain itu ada dua pemeriksaan yang bukan AI: **membaca metadata foto** atau EXIF, misalnya jejak Photoshop, dan **Error Level Analysis**, yaitu teknik forensik untuk melihat bagian foto yang tingkat kompresinya berbeda.
>
> Kontribusi kami bukan modelnya, tetapi **cara menggabungkan hasilnya, mengujinya, dan menyampaikan keputusan sesuai adab tabayyun**.

### Dataset

> Untuk menguji, kami memakai dua dataset publik:
>
> 1. **Tiny-GenImage** untuk gambar. Isinya foto asli dan gambar buatan tujuh generator AI, misalnya Midjourney, Stable Diffusion, dan BigGAN.
> 2. **ASVspoof 2019 LA** untuk suara. Isinya rekaman manusia asli dan suara hasil sintesis atau kloning.
>
> Dari masing-masing kami ambil secara acak 400 contoh untuk menyetel ambang dan 400 contoh lain untuk pengujian, setengah asli dan setengah palsu. Kedua kelompok itu tidak ada yang tumpang tindih.

### Hasil

> Hasilnya kami sampaikan apa adanya:
>
> - **Suara**: ROC-AUC **0,85**, dan **tidak ada satu pun suara asli yang dituduh palsu**.
> - **Gambar**: masih lemah, ROC-AUC **0,63**, dan **12 persen** foto asli diberi tanda merah. Gambar Midjourney cukup terdeteksi, tapi gambar BigGAN hampir tidak terdeteksi.
> - Setelah media dikompres seperti di WhatsApp, detektor gambar turun ke tingkat **menebak acak**, sedangkan detektor suara tetap cukup baik.
>
> Kami juga menemukan kelemahan saat menguji suara asli kami sendiri. Voice note yang sangat bersih karena peredam noise di HP justru dianggap AI. Sebaliknya, suara AI bisa lolos kalau ditambah sedikit desis. Artinya model ini lebih banyak menilai kebersihan rekaman daripada suaranya. Ini kami tulis di laporan sebagai keterbatasan.
>
> Semua fitur etika, misalnya menolak tanpa persetujuan, menghapus media, dan menolak identifikasi, punya pengujian otomatis. Total ada **79 pengujian, dan semuanya lolos**.

### Keterbatasan dan penutup

> Jadi keterbatasannya: modelnya tidak dilatih ulang dengan data Indonesia, detektor gambar lemah terhadap kompresi, detektor suara peka terhadap noise, dan sistem ini tidak memeriksa kebenaran isi beritanya. Karena itulah hasilnya selalu kami sebut **indikasi**, bukan vonis, dan pengguna selalu diarahkan ke situs cek fakta.
>
> Kesimpulannya, teknologi pendeteksi deepfake belum sempurna. Tapi dengan prinsip tabayyun, kita bisa merancang sistem yang **jujur tentang ketidakpastiannya**, berhati-hati agar tidak menuduh orang, dan mengajak pengguna untuk **periksa dulu, baru sebarkan**.
>
> Sekian presentasi dari kami. Wassalamu'alaikum warahmatullahi wabarakatuh.

---

## Persiapan Tanya Jawab

**"Kalian melatih modelnya sendiri?"**
Tidak. Kami memakai tiga model pralatih dari Hugging Face. Yang kami buat adalah sistem penggabungannya, Tabayyun Engine, aturan etika, aplikasi web, dan evaluasinya.

**"Di bagian mana deep learning-nya?"**
Di folder `src/fatabayyanu/analyzers/`. Model dimuat di `base.py` baris 91 dengan `pipeline()` dari Hugging Face, dan nama ketiga model ada di `config.py`.

**"Kenapa tidak langsung bilang asli atau palsu?"**
Karena modelnya bisa salah. Menuduh media asli sebagai palsu bisa merusak kehormatan orang (*Hifz al-'Irdh*), dan kaidah *dar'ul mafasid* mendahulukan menolak kerusakan. Jadi kami pakai tiga tingkat, dan merah hanya diberikan kalau skornya di atas 0,80.

**"Kalau hasilnya hijau, berarti asli?"**
Tidak. Hijau artinya *tidak ditemukan indikasi*. Pada data uji, 77,5 persen gambar palsu tidak masuk zona merah. Karena itu pengguna tetap diarahkan ke situs cek fakta.

**"Kenapa suara asli saya dibilang AI?"**
Detektor suaranya peka terhadap kebersihan rekaman. Voice note yang sangat bersih karena peredam noise bisa dianggap AI. Ini sudah kami uji dan tulis di laporan, Tabel V.

**"Apakah memakai AI untuk membuatnya?"**
Ya. Sesuai tata tertib 7.2, kami memakai AI generatif (Claude) sebagai alat bantu penyusunan kode dan laporan, dan itu kami nyatakan di bagian Pernyataan Penggunaan AI di laporan. Semua angka hasil berasal dari pengujian yang benar-benar dijalankan.
