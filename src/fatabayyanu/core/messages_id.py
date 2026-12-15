"""Template pesan berbahasa Indonesia.

Gaya bahasa: santun, edukatif, tidak menghakimi pengirim (hikmah wal mau'izhah hasanah).
Pesan tidak pernah memakai kata vonis mutlak; hal ini diuji di tests/unit/test_tabayyun_engine.py.
"""

from __future__ import annotations

from fatabayyanu.schemas import Verdict

# Kata/frasa yang DILARANG muncul di pesan verdict (vonis mutlak = berpotensi fitnah).
BANNED_ABSOLUTE_PHRASES = (
    "pasti palsu",
    "pasti hoaks",
    "pasti asli",
    "100%",
    "terbukti palsu",
    "terbukti asli",
    "dijamin asli",
)

HEADLINES: dict[Verdict, str] = {
    Verdict.INDIKASI_KUAT: "🟥 Indikasi Kuat Manipulasi",
    Verdict.MERAGUKAN: "🟨 Meragukan — Perlu Tabayyun Lebih Lanjut",
    Verdict.TIDAK_DITEMUKAN: "🟩 Tidak Ditemukan Indikasi Manipulasi",
    Verdict.TIDAK_DAPAT_DIANALISIS: "⬜ Belum Dapat Dianalisis",
}

MESSAGES: dict[Verdict, str] = {
    Verdict.INDIKASI_KUAT: (
        "Sistem menemukan beberapa tanda yang umumnya muncul pada media hasil rekayasa "
        "atau buatan AI. Ini adalah indikasi, bukan vonis: tetap telusuri sumber aslinya "
        "dan rujuk hasil pemeriksa fakta resmi sebelum menyimpulkan."
    ),
    Verdict.MERAGUKAN: (
        "Sinyal yang ditemukan belum cukup kuat untuk menyatakan media ini rekayasa, "
        "tetapi juga belum cukup untuk menenangkan. Lakukan tabayyun: cari sumber pertama, "
        "bandingkan dengan kanal resmi tokoh/lembaga terkait, dan gunakan tautan cek fakta di bawah."
    ),
    Verdict.TIDAK_DITEMUKAN: (
        "Sistem tidak menemukan tanda manipulasi yang jelas. Namun teknologi deteksi memiliki "
        "keterbatasan, dan media asli pun bisa dipakai dengan narasi yang menyesatkan. "
        "Pastikan konteks dan sumbernya benar."
    ),
    Verdict.TIDAK_DAPAT_DIANALISIS: (
        "Media ini belum dapat dianalisis secara memadai (format tidak didukung, kualitas terlalu "
        "rendah, atau tidak ada wajah/suara yang dapat diperiksa). Sistem memilih tidak menebak."
    ),
}

NUDGES: dict[Verdict, str] = {
    Verdict.INDIKASI_KUAT: (
        "🤲 Mohon tahan untuk tidak meneruskan media ini. Menyebarkan kabar yang belum jelas "
        "dapat menjadi fitnah dan merusak kehormatan orang lain (QS. Al-Hujurat: 6)."
    ),
    Verdict.MERAGUKAN: (
        "⏸️ Sebaiknya jangan diteruskan dulu sampai jelas sumbernya. "
        "\"Cukuplah seseorang dianggap berdusta bila ia menceritakan semua yang ia dengar.\" (HR. Muslim)"
    ),
    Verdict.TIDAK_DITEMUKAN: (
        "✅ Bila hendak membagikan, sertakan sumber aslinya dan pastikan isinya membawa manfaat."
    ),
    Verdict.TIDAK_DAPAT_DIANALISIS: (
        "⏸️ Karena belum dapat diperiksa, sebaiknya jangan diteruskan sampai sumbernya jelas."
    ),
}

DISCLAIMER = (
    "Fatabayyanu adalah alat bantu (wasilah) untuk tabayyun, bukan hakim kebenaran. "
    "Hasil analisis AI dapat keliru; keputusan akhir tetap pada penelusuran sumber dan "
    "pemeriksa fakta manusia."
)

PRIVACY_POLICY = (
    "🔒 <b>Kebijakan Privasi Singkat</b>\n"
    "1. Media yang Anda kirim hanya dipakai untuk analisis dan <b>dihapus otomatis</b> "
    "segera setelah selesai (paling lama 10 menit).\n"
    "2. Kami hanya menyimpan <i>sidik jari digital</i> (hash) media dan hasil analisis, "
    "tanpa menyimpan foto/suara/video Anda. ID pengguna hanya berupa ID sesi acak dan disimpan "
    "dalam bentuk tersamar (hash).\n"
    "3. Sistem <b>tidak</b> melakukan pengenalan wajah atau identifikasi siapa orang di dalam media.\n"
    "4. Teks keterangan yang Anda kirim dapat diteruskan ke layanan pencarian cek fakta.\n"
    "5. Riwayat pemeriksaan hanya ada selama halaman dibuka dan hilang saat halaman ditutup."
)

IDENTIFICATION_REFUSAL = (
    "🙏 Mohon maaf, Fatabayyanu tidak melakukan identifikasi siapa orang di dalam foto/video/suara. "
    "Fitur itu sengaja tidak dibuat untuk mencegah tajassus (memata-matai) dan menjaga "
    "kehormatan setiap orang (QS. Al-Hujurat: 12). Silakan kirim medianya bila ingin diperiksa "
    "indikasi manipulasinya."
)

ABOUT_TABAYYUN = (
    "📖 <b>Mengapa Tabayyun?</b>\n\n"
    "<b>QS. Al-Hujurat: 6</b>\n"
    "يَا أَيُّهَا الَّذِينَ آمَنُوا إِن جَاءَكُمْ فَاسِقٌ بِنَبَإٍ فَتَبَيَّنُوا أَن تُصِيبُوا قَوْمًا "
    "بِجَهَالَةٍ فَتُصْبِحُوا عَلَىٰ مَا فَعَلْتُمْ نَادِمِينَ\n"
    "<i>\"Wahai orang-orang yang beriman, jika seorang fasik datang kepadamu membawa suatu berita, "
    "maka telitilah kebenarannya, agar kamu tidak mencelakakan suatu kaum karena ketidaktahuan(mu) "
    "yang berakibat kamu menyesali perbuatanmu itu.\"</i>\n\n"
    "Prinsip ini diterapkan dalam bot:\n"
    "• Tidak ada vonis mutlak, hanya tingkat indikasi beserta alasannya.\n"
    "• Ambang keputusan dibuat hati-hati agar tidak menuduh media asli sebagai palsu.\n"
    "• Ajakan menahan diri sebelum menyebarkan (mencegah namimah dan fitnah).\n"
    "• Media Anda dihapus otomatis dan tidak ada identifikasi orang (Hifz al-'Irdh).\n\n"
    "<i>Terjemahan: Qur'an Kemenag RI.</i>"
)
