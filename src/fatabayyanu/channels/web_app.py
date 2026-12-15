"""Web UI Fatabayyanu (Streamlit).

Konsep visual: "sanad pemeriksaan". Hasil tiap modul disusun sebagai rantai, seperti rantai
periwayat yang diuji dalam tradisi tabayyun, dan verdict ditampilkan sebagai segel khatam.

Jalankan API terlebih dahulu, lalu:
    streamlit run src/fatabayyanu/channels/web_app.py --server.port 8502
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import uuid
from datetime import datetime
from html import escape

import httpx
import streamlit as st

from fatabayyanu.core.messages_id import ABOUT_TABAYYUN, DISCLAIMER, IDENTIFICATION_REFUSAL, PRIVACY_POLICY
from fatabayyanu.privacy.guards import is_identification_request

API_URL = os.getenv("FTB_API_URL", "http://127.0.0.1:8000")

VERDICT = {
    "indikasi_kuat_manipulasi": {"color": "#b4362b", "tint": "#f8e9e7", "title": "Indikasi kuat manipulasi"},
    "meragukan_perlu_tabayyun": {"color": "#b7791f", "tint": "#f8f0e0", "title": "Meragukan, perlu tabayyun lanjut"},
    "tidak_ditemukan_indikasi": {"color": "#2f7d55", "tint": "#e5f1ea", "title": "Tidak ditemukan indikasi manipulasi"},
    "tidak_dapat_dianalisis": {"color": "#5b6577", "tint": "#eceef2", "title": "Belum dapat dianalisis"},
}
SHORT = {
    "indikasi_kuat_manipulasi": "Indikasi kuat",
    "meragukan_perlu_tabayyun": "Meragukan",
    "tidak_ditemukan_indikasi": "Tidak ada indikasi",
    "tidak_dapat_dianalisis": "Tidak dapat dianalisis",
}
MEDIA_LABEL = {"image": "Foto", "audio": "Rekaman suara", "video": "Video", "unknown": "Format tidak dikenal"}
ACCEPTED = ["jpg", "jpeg", "png", "webp", "ogg", "oga", "opus", "mp3", "wav", "m4a", "mp4", "mov", "webm"]

st.set_page_config(page_title="Fatabayyanu: periksa dulu, baru sebarkan", page_icon="🔎", layout="wide",
                   initial_sidebar_state="collapsed")  # sidebar disembunyikan lewat CSS

# ----------------------------------------------------------------------------- gaya
CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Reem+Kufi:wght@500;600;700&display=swap" rel="stylesheet">
<style>
:root {
  --ink:#11302b; --ink-2:#3f5752; --ink-3:#6f8580; --paper:#f5f8f7; --sheet:#ffffff;
  --rule:#d4e0dc; --lapis:#0f766e; --gold:#a87a24;
  --sans:'Plus Jakarta Sans', system-ui, sans-serif; --kufi:'Reem Kufi', var(--sans); --arab:'Amiri', serif;
}
html, body, .stApp, .stMarkdown, button, input, textarea, label { font-family: var(--sans) !important; }
.block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1200px; }
.stMarkdown p { line-height: 1.6; }

/* ---------- kepala halaman */
.mast { display:grid; grid-template-columns: 1fr auto; gap: 32px; align-items:end;
        padding-bottom: 22px; border-bottom: 2px solid var(--ink); margin-bottom: 8px; }
.wordmark { font-family: var(--kufi); font-weight: 700; font-size: 3.1rem; line-height: 1; color: var(--ink);
            letter-spacing: .005em; }
.lede { margin: 12px 0 0; color: var(--ink-2); font-size: 1.04rem; max-width: 34em; line-height: 1.55; }
.mast-r { text-align: right; }
.ar-big { font-family: var(--arab); font-size: 3.4rem; line-height: 1.5; color: var(--lapis); direction: rtl; }
.ar-note { font-size: .86rem; color: var(--ink-3); margin-top: 4px; }
.sysline { font-size: .85rem; color: var(--ink-2); margin: 10px 0 18px; display:flex; gap: 18px; flex-wrap: wrap; }
.sysline span::before { content:""; display:inline-block; width:8px; height:8px; border-radius:50%;
                        background: var(--c, #2f7d55); margin-right: 7px; vertical-align: 1px; }

/* ---------- panel masukan */
.step-h { display:flex; align-items:center; gap: 10px; margin: 4px 0 6px; font-weight: 650; color: var(--ink);
          font-size: 1rem; }
.step-h b { display:inline-grid; place-items:center; width: 24px; height: 24px; border-radius: 50%;
            border: 1.5px solid var(--lapis); color: var(--lapis); font-size: .8rem; font-weight: 700; }
.fileinfo { display:grid; grid-template-columns: auto 1fr; gap: 2px 14px; font-size: .84rem; margin-top: 8px; }
.fileinfo dt { color: var(--ink-3); } .fileinfo dd { margin:0; color: var(--ink); word-break: break-all; }
.hint { font-size: .84rem; color: var(--ink-3); margin-top: 6px; }

/* ---------- keadaan kosong */
.empty { border: 1.5px dashed var(--rule); border-radius: 12px; padding: 36px 32px; display:grid;
         grid-template-columns: 120px 1fr; gap: 28px; align-items:center; background: var(--sheet); }
.empty h3 { margin: 0 0 8px; font-size: 1.15rem; color: var(--ink); }
.empty ul { margin: 0; padding-left: 18px; color: var(--ink-2); font-size: .92rem; line-height: 1.7; }

.manual { margin-top: 14px; padding: 16px 20px; border-radius: 12px; background: var(--sheet);
          border: 1px solid var(--rule); }
.manual p { margin: 0 0 8px; color: var(--ink-2); font-size: .92rem; }
ul.sites { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: 10px 26px; }
ul.sites li { margin: 0; }
ul.sites a { color: var(--lapis); font-weight: 650; text-decoration: none; border-bottom: 1.5px solid #9fd3c8; }
ul.sites a:hover { border-bottom-color: var(--lapis); }
ul.sites small { display: block; color: var(--ink-3); font-size: .78rem; margin-top: 2px; }
/* ---------- verdict + segel */
.verdict { display:grid; grid-template-columns: 150px 1fr; gap: 26px; align-items:center; padding: 22px 24px;
           border-radius: 12px; background: var(--tint); border-left: 5px solid var(--vc); }
.verdict h2 { margin: 0 0 8px; font-size: 1.55rem; line-height: 1.2; color: var(--vc); font-weight: 700; }
.verdict p { margin: 0; color: var(--ink-2); line-height: 1.6; max-width: 38em; }
.seal { width: 150px; height: 150px; }
.seal text { font-family: var(--kufi); }
@media (prefers-reduced-motion: no-preference) {
  .seal { animation: stamp .55s cubic-bezier(.2,.9,.3,1.25) both; }
  @keyframes stamp { from { transform: scale(.6) rotate(-22.5deg); opacity: 0; } to { transform: none; opacity: 1; } }
}
.scale { margin: 14px 0 0; }
.scale-track { position: relative; height: 6px; display:flex; border-radius: 3px; }
.scale-track i { display:block; height:100%; }
.scale-track .pin { position:absolute; top:-7px; width: 3px; height: 20px; background: var(--ink); border-radius: 2px;
                    transform: translateX(-1.5px); }
.scale-l { display:flex; justify-content: space-between; gap: 8px; font-size: .74rem; color: var(--ink-3); margin-top: 7px; white-space: nowrap; }
.facts { display:flex; gap: 28px; flex-wrap: wrap; margin: 16px 2px 4px; font-size: .88rem; color: var(--ink-2); }
.facts b { display:block; font-size: 1.05rem; color: var(--ink); font-weight: 650; }
.note { border-left: 3px solid var(--gold); padding: 10px 14px; margin: 18px 0 8px; color: var(--ink);
        background: #faf6ec; border-radius: 0 8px 8px 0; font-size: .95rem; line-height: 1.55; }

/* ---------- sanad pemeriksaan */
.sanad-h { font-weight: 700; font-size: 1.08rem; margin: 22px 0 2px; color: var(--ink); }
.sanad-sub { font-size: .86rem; color: var(--ink-3); margin-bottom: 10px; }
ol.sanad { list-style: none; margin: 0; padding: 0 0 0 26px; position: relative; }
ol.sanad::before { content:""; position:absolute; left: 7px; top: 10px; bottom: 14px; width: 2px; background: var(--rule); }
ol.sanad li { position: relative; padding: 4px 0 16px; }
ol.sanad li::before { content:""; position:absolute; left: -25px; top: 8px; width: 14px; height: 14px; border-radius: 50%;
                      background: var(--sheet); border: 3px solid var(--nc, #c3c9d6); }
.n-h { display:flex; justify-content: space-between; gap: 12px; align-items: baseline; }
.n-h strong { color: var(--ink); font-weight: 650; }
.n-h span { font-weight: 700; color: var(--nc, var(--ink-3)); font-size: .95rem; white-space: nowrap; }
.n-bar { height: 5px; background: #e3ece9; border-radius: 3px; margin: 7px 0 6px; max-width: 520px; }
.n-bar i { display:block; height:100%; border-radius: 3px; background: var(--nc, #c3c9d6); }
.n-e { font-size: .88rem; color: var(--ink-2); margin: 0; line-height: 1.5; max-width: 44em; }
.n-r { font-size: .78rem; color: var(--ink-3); margin-top: 3px; }

/* ---------- metadata */
dl.meta { display:grid; grid-template-columns: 180px 1fr; gap: 8px 18px; font-size: .9rem; margin: 6px 0 12px; }
dl.meta dt { color: var(--ink-3); } dl.meta dd { margin: 0; color: var(--ink); word-break: break-all; }

/* ---------- elemen Streamlit */
div[data-testid="stTabs"] button p { font-weight: 600; font-size: .95rem; }
section[data-testid="stSidebar"], div[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"],
button[data-testid="stExpandSidebarButton"] { display: none !important; }
.stButton button:focus-visible, .stDownloadButton button:focus-visible, a:focus-visible {
  outline: 3px solid #8fd3c4 !important; outline-offset: 2px; }

@media (max-width: 760px) {
  .block-container { padding-top: 3.6rem; }
  .mast { grid-template-columns: 1fr; } .mast-r { text-align: left; }
  .wordmark { font-size: 2.3rem; } .ar-big { font-size: 2.5rem; direction: ltr; }
  .verdict, .empty { grid-template-columns: 1fr; } dl.meta { grid-template-columns: 1fr; }
}
</style>
"""
# Baris kosong memutus blok HTML di Markdown, jadi dibuang sebelum disuntikkan.
st.markdown(re.sub(r"\n\s*\n", "\n", CSS), unsafe_allow_html=True)


# ----------------------------------------------------------------------------- utilitas
def html_to_md(text: str) -> str:
    text = text.replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*")
    return re.sub(r"<[^>]+>", "", text).replace("\n", "  \n")


def pct(x: float | None) -> str:
    return "—" if x is None else f"{x * 100:.0f}%"


def seconds(ms: int) -> str:
    return f"{ms / 1000:.1f}".replace(".", ",") + " detik"


def zone_color(s: float | None, lo: float, hi: float) -> str:
    if s is None:
        return "#c3c9d6"
    return VERDICT["indikasi_kuat_manipulasi"]["color"] if s >= hi else \
        VERDICT["meragukan_perlu_tabayyun"]["color"] if s >= lo else VERDICT["tidak_ditemukan_indikasi"]["color"]


def khatam_points(cx: float, cy: float, r: float) -> str:
    """Bintang segi delapan (khatam): dua persegi bertumpuk, 16 titik sudut."""
    inner = r * math.cos(math.pi / 4) / math.cos(math.pi / 8)
    pts = []
    for k in range(16):
        ang = -math.pi / 2 + k * math.pi / 8
        rad = r if k % 2 == 0 else inner
        pts.append(f"{cx + rad * math.cos(ang):.1f},{cy + rad * math.sin(ang):.1f}")
    return " ".join(pts)


def seal_svg(score: float | None, color: str) -> str:
    label = "—" if score is None else f"{score * 100:.0f}"
    unit = "" if score is None else "%"
    return f"""<svg class="seal" viewBox="0 0 150 150" role="img" aria-label="Skor indikasi {label}{unit}">
  <polygon points="{khatam_points(75, 75, 72)}" fill="{color}"/>
  <polygon points="{khatam_points(75, 75, 60)}" fill="none" stroke="#ffffff" stroke-opacity=".45" stroke-width="1.5"/>
  <circle cx="75" cy="75" r="40" fill="#ffffff"/>
  <text x="75" y="80" text-anchor="middle" font-size="30" font-weight="700" fill="{color}">{label}<tspan
    font-size="15" dx="1">{unit}</tspan></text>
  <text x="75" y="100" text-anchor="middle" font-size="10" fill="#6f8580">skor indikasi</text>
</svg>"""


@st.cache_data(ttl=15, show_spinner=False)
def api_health() -> dict | None:
    try:
        r = httpx.get(f"{API_URL}/v1/health", timeout=4)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def report_markdown(rep: dict, filename: str) -> str:
    t = rep["tabayyun"]
    lines = [
        "# Laporan Tabayyun Fatabayyanu", "",
        f"- **Berkas:** {filename}",
        f"- **Waktu:** {datetime.now():%d-%m-%Y %H:%M}",
        f"- **ID analisis:** `{rep['analysis_id']}`",
        f"- **Jenis media:** {MEDIA_LABEL.get(rep['media_type'], rep['media_type'])}",
        f"- **SHA-256:** `{rep['media_sha256']}`", "",
        f"## {VERDICT[t['verdict']]['title']}",
        f"Skor indikasi terkalibrasi: **{pct(t['calibrated_score'])}**", "",
        t["message"], "", f"> {t['nudge']}", "",
        "## Sanad pemeriksaan", "| Modul | Temuan | Bobot | Penjelasan |", "|---|---|---|---|",
    ]
    for m in rep["modules"]:
        if not m["available"]:
            status = "tidak tersedia"
        else:
            status = pct(m["score"]) if m["score"] is not None else "tanpa sinyal"
        lines.append(f"| {m['name']} | {status} | {m['weight']} | {m['explanation'].replace('|', '/')} |")
    lines += ["", "## Tautan penelusuran fakta"] + [f"- [{lk['label']}]({lk['url']})" for lk in rep["factcheck_links"]]
    lines += ["", "---", f"*{rep['disclaimer']}*"]
    return "\n".join(lines)


def media_kind(name: str) -> str:
    ext = name.rsplit(".", 1)[-1].lower()
    if ext in ("jpg", "jpeg", "png", "webp"):
        return "image"
    if ext in ("mp4", "mov", "webm"):
        return "video"
    return "audio"


def clean_label(label: str) -> str:
    """Buang emoji di depan label tautan dari API agar tampilan tenang."""
    return re.sub(r"^\W+", "", label).strip()


def manual_links() -> str:
    return "<ul class='sites'>" + "".join(
        f"<li><a href='{url}' target='_blank' rel='noopener'>{name}</a><small>{who}</small></li>"
        for name, who, url in FACTCHECK_SITES) + "</ul>"


# ----------------------------------------------------------------------------- state
ss = st.session_state
ss.setdefault("session_ref", uuid.uuid4().hex)  # ID sesi acak, bukan identitas pengguna
ss.setdefault("history", [])
ss.setdefault("report", None)
ss.setdefault("report_file", None)
ss.setdefault("ticket", None)

health = api_health()
th = (health or {}).get("thresholds") or {}
TAU_LOW, TAU_HIGH = float(th.get("tau_low", 0.35)), float(th.get("tau_high", 0.80))

FACTCHECK_SITES = [
    ("TurnBackHoax", "Mafindo", "https://turnbackhoax.id/"),
    ("CekFakta.com", "kolaborasi media Indonesia", "https://cekfakta.com/"),
    ("Google Fact Check Explorer", "arsip cek fakta global", "https://toolbox.google.com/factcheck/explorer"),
]

# ----------------------------------------------------------------------------- kepala
st.markdown(
    """
<header class="mast">
  <div>
    <div class="wordmark">Fatabayyanu</div>
    <p class="lede">Periksa foto, rekaman suara, atau video yang Anda terima sebelum ikut menyebarkannya.
    Setiap hasil disertai alasan, bukti, dan jalan untuk menelusuri sumber aslinya.</p>
  </div>
  <div class="mast-r">
    <div class="ar-big" lang="ar">فَتَبَيَّنُوا</div>
    <div class="ar-note">"maka telitilah kebenarannya", QS. Al-Hujurat: 6</div>
  </div>
</header>
""",
    unsafe_allow_html=True,
)
if health:
    models = health.get("models") or {}
    names = {"face": "Detektor wajah", "synthetic": "Detektor gambar AI", "audio": "Detektor suara"}
    parts = ["<span>Server siap</span>"] + [
        f"<span style='--c:{'#2f7d55' if models.get(k) == 'ok' else '#b4362b'}'>{v}</span>" for k, v in names.items()
    ]
    st.markdown(f"<div class='sysline'>{''.join(parts)}</div>", unsafe_allow_html=True)
else:
    st.markdown("<div class='sysline'><span style='--c:#b4362b'>Server analisis tidak terhubung. Jalankan "
                f"<code>python -m fatabayyanu.api</code> ({API_URL}), lalu periksa ulang.</span></div>",
                unsafe_allow_html=True)
    if st.button("Periksa ulang koneksi"):
        api_health.clear()
        st.rerun()

tab_check, tab_history, tab_about = st.tabs(["Periksa media", "Riwayat sesi ini", "Tentang tabayyun"])

# ============================================================================= TAB: PERIKSA
with tab_check:
    left, right = st.columns([0.9, 1.35], gap="large")

    # --------------------------------------------------------------- masukan
    with left:
        st.markdown("<div class='step-h'><b>1</b>Pilih media</div>", unsafe_allow_html=True)
        uploaded = st.file_uploader("Foto, rekaman suara, atau video, paling besar 20 MB", type=ACCEPTED)
        if uploaded:
            kind = media_kind(uploaded.name)
            if kind == "image":
                st.image(uploaded, width="stretch")
            elif kind == "video":
                st.video(uploaded)
            else:
                st.audio(uploaded)
            kb = uploaded.size / 1024
            size = f"{kb / 1024:.1f} MB".replace(".", ",") if kb > 1024 else f"{kb:.0f} KB"
            st.markdown(f"<dl class='fileinfo'><dt>Berkas</dt><dd>{escape(uploaded.name)}</dd>"
                        f"<dt>Jenis</dt><dd>{MEDIA_LABEL[kind]}</dd><dt>Ukuran</dt><dd>{size}</dd></dl>",
                        unsafe_allow_html=True)

        st.markdown("<div class='step-h' style='margin-top:18px'><b>2</b>Tulis klaim yang menyertainya</div>",
                    unsafe_allow_html=True)
        caption = st.text_area(
            "Klaim yang beredar bersama media ini (boleh dikosongkan)",
            placeholder="Contoh: rekaman Ustadz X yang menyebut …", height=84, max_chars=300,
            help="Dipakai untuk mencari artikel cek fakta yang membahas klaim yang sama.",
        )

        st.markdown("<div class='step-h' style='margin-top:18px'><b>3</b>Setujui penggunaan data</div>",
                    unsafe_allow_html=True)
        with st.expander("Apa yang terjadi pada media saya?"):
            st.markdown(html_to_md(PRIVACY_POLICY))
        consent = st.checkbox("Saya setuju media ini dianalisis lalu dihapus otomatis")
        go = st.button("Periksa media", type="primary", width="stretch",
                       disabled=not (uploaded and consent and health))
        if not health:
            st.markdown("<div class='hint'>Tombol aktif setelah server analisis terhubung.</div>",
                        unsafe_allow_html=True)
        elif not uploaded:
            st.markdown("<div class='hint'>Pilih media terlebih dahulu.</div>", unsafe_allow_html=True)
        elif not consent:
            st.markdown("<div class='hint'>Centang persetujuan untuk melanjutkan.</div>", unsafe_allow_html=True)

    # --------------------------------------------------------------- proses
    with right:
        if go and uploaded and is_identification_request(caption):
            # Tajassus: permintaan identifikasi ditolak sebelum media dikirim ke server
            st.warning(IDENTIFICATION_REFUSAL)
            st.stop()
        if go and uploaded:
            with st.status("Memeriksa media…", expanded=True) as status:
                st.write("Mengirim media ke server analisis")
                try:
                    resp = httpx.post(
                        f"{API_URL}/v1/analyze",
                        files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                        data={"consent": "true", "caption": caption, "channel": "web", "user_ref": ss.session_ref},
                        timeout=300,
                    )
                except httpx.HTTPError as exc:
                    status.update(label="Server analisis tidak dapat dihubungi", state="error")
                    st.error(f"Koneksi ke {API_URL} gagal ({type(exc).__name__}). Pastikan server berjalan, "
                             "lalu periksa ulang.")
                    st.stop()
                if resp.status_code != 200:
                    status.update(label="Pemeriksaan gagal", state="error")
                    try:
                        detail = resp.json().get("detail", resp.text)
                    except ValueError:
                        detail = resp.text
                    st.error(f"Server menolak permintaan ({resp.status_code}): {detail}")
                    st.stop()
                rep = resp.json()
                status.update(label=f"Pemeriksaan selesai dalam {seconds(rep['processing_ms'])}", state="complete",
                              expanded=False)
            ss.report, ss.report_file, ss.ticket = rep, uploaded.name, None
            ss.history.insert(0, {
                "Waktu": datetime.now().strftime("%H:%M:%S"),
                "Berkas": uploaded.name,
                "Jenis": MEDIA_LABEL.get(rep["media_type"], rep["media_type"]),
                "Hasil": SHORT[rep["tabayyun"]["verdict"]],
                "Skor": pct(rep["tabayyun"]["calibrated_score"]),
                "ID analisis": rep["analysis_id"][:12],
            })

        rep = ss.report
        if not rep:
            st.markdown(
                f"""<div class="empty">{seal_svg(None, '#d4e0dc')}
<div><h3>Hasil pemeriksaan akan tampil di sini</h3>
<ul><li>Tingkat indikasi manipulasi, tanpa vonis mutlak</li>
<li>Temuan setiap detektor beserta alasannya</li>
<li>Bukti visual dan metadata berkas</li>
<li>Tautan untuk menelusuri sumber dan cek fakta</li></ul></div></div>
<div class="manual"><p>Yang beredar hanya berupa teks atau tautan? Cari dulu di situs cek fakta:</p>
{manual_links()}</div>""",
                unsafe_allow_html=True,
            )
        else:
            t = rep["tabayyun"]
            v = VERDICT[t["verdict"]]
            p = t["calibrated_score"]
            pin = "" if p is None else f"<span class='pin' style='left:{p * 100:.1f}%'></span>"
            st.markdown(
                f"""<section class="verdict" style="--vc:{v['color']};--tint:{v['tint']}">
{seal_svg(p, v['color'])}
<div><h2>{v['title']}</h2><p>{escape(t['message'])}</p>
<div class="scale"><div class="scale-track">
<i style="width:{TAU_LOW * 100:.1f}%;background:#bcdcc9;border-radius:3px 0 0 3px"></i>
<i style="width:{(TAU_HIGH - TAU_LOW) * 100:.1f}%;background:#ecd6a6"></i>
<i style="width:{(1 - TAU_HIGH) * 100:.1f}%;background:#e7bab4;border-radius:0 3px 3px 0"></i>{pin}</div>
<div class="scale-l"><span>Tidak ada indikasi</span><span>Meragukan</span><span>Indikasi kuat</span></div>
</div></div></section>
<div class="manual"><p>Cek juga di situs cek fakta, siapa tahu kabar ini sudah pernah diperiksa:</p>
{manual_links()}</div>""",
                unsafe_allow_html=True,
            )

            active = [m for m in rep["modules"] if m["available"] and m["score"] is not None and m["weight"] > 0]
            st.markdown(
                f"""<div class="facts">
<div>Berkas<b>{escape(ss.report_file or '-')}</b></div>
<div>Jenis media<b>{MEDIA_LABEL.get(rep['media_type'], rep['media_type'])}</b></div>
<div>Detektor yang menentukan<b>{len(active)} dari {len(rep['modules'])}</b></div>
<div>Waktu pemeriksaan<b>{seconds(rep['processing_ms'])}</b></div></div>
<div class="note">{escape(clean_label(t['nudge']))}</div>""",
                unsafe_allow_html=True,
            )

            # ---------------- sanad pemeriksaan
            items = []
            for m in rep["modules"]:
                s = m["score"]
                supporting = m["weight"] == 0
                if not m["available"]:
                    val, color = "tidak tersedia", "#c3c9d6"
                elif s is None:
                    val, color = "tanpa sinyal", "#c3c9d6"
                elif supporting:
                    val, color = f"heuristik {pct(s)}", "#9aa3b8"
                else:
                    val, color = pct(s), zone_color(s, TAU_LOW, TAU_HIGH)
                role = ("Ikut menentukan hasil" if not supporting
                        else "Bukti pendukung untuk dicermati manusia, tidak ikut menentukan hasil")
                width = 0 if s is None else s * 100
                items.append(
                    f"<li style='--nc:{color}'><div class='n-h'><strong>{escape(m['name'])}</strong>"
                    f"<span>{val}</span></div><div class='n-bar'><i style='width:{width:.1f}%'></i></div>"
                    f"<p class='n-e'>{escape(m['explanation'])}</p><div class='n-r'>{role}, bobot {str(m['weight']).replace('.', ',')}</div>"
                    f"</li>"
                )
            st.markdown(
                "<div class='sanad-h'>Sanad pemeriksaan</div><div class='sanad-sub'>Setiap detektor diperiksa "
                "satu per satu, seperti rantai periwayat yang diuji sebelum sebuah kabar diterima.</div>"
                f"<ol class='sanad'>{''.join(items)}</ol>",
                unsafe_allow_html=True,
            )

            r_ev, r_meta, r_fact, r_rep = st.tabs(["Bukti visual", "Metadata berkas", "Telusuri sumber",
                                                   "Simpan & tindak lanjut"])

            with r_ev:
                evidences = [e for m in rep["modules"] for e in m.get("evidence", [])]
                if not evidences:
                    st.info("Media ini tidak menghasilkan bukti visual.")
                else:
                    cols = st.columns(2)
                    for i, e in enumerate(evidences):
                        cols[i % 2].image(base64.b64decode(e["png_base64"]), caption=e["title"], width="stretch")
                    st.caption("Pada heatmap ELA, area yang jauh lebih terang dari sekitarnya patut dicermati, "
                               "tetapi tidak cukup sebagai bukti tunggal.")

            with r_meta:
                meta = next((m for m in rep["modules"] if m["name"] == "Metadata Forensik"), None)
                d = (meta or {}).get("details", {})
                rows = {
                    "SHA-256": d.get("sha256") or rep["media_sha256"],
                    "Perceptual hash": d.get("phash") or "—",
                    "Kolom EXIF": d.get("exif_fields", 0),
                    "Software": d.get("software") or "—",
                    "Jejak penyunting": ", ".join(d.get("editing_software_markers") or []) or "tidak ada",
                    "Penanda AI generatif": ", ".join(d.get("ai_generator_markers") or []) or "tidak ada",
                    "Manifest C2PA": "ada" if d.get("c2pa_manifest_present") else "tidak ada",
                }
                st.markdown("<dl class='meta'>" + "".join(
                    f"<dt>{escape(k)}</dt><dd>{escape(str(val))}</dd>" for k, val in rows.items()) + "</dl>",
                    unsafe_allow_html=True)
                if meta:
                    st.caption(meta["explanation"])
                if d.get("exif_sample"):
                    with st.expander("Lihat isi EXIF"):
                        st.json(d["exif_sample"])

            with r_fact:
                claims = rep.get("factcheck_claims") or []
                if claims:
                    st.markdown("**Klaim serupa yang pernah diperiksa**")
                    for c in claims:
                        with st.container(border=True):
                            st.markdown(f"**{c.get('rating') or 'Tanpa rating'}**, {c.get('publisher') or ''}")
                            st.write(c["text"])
                            if c.get("url"):
                                st.link_button("Baca artikel cek fakta", c["url"])
                if rep["media_type"] in ("image", "video"):
                    st.markdown("Cari tahu di mana media ini pertama kali muncul. Unggah foto atau tangkapan layar "
                                "videonya ke salah satu layanan berikut:")
                else:
                    st.markdown("Telusuri apakah klaim ini sudah pernah diperiksa:")
                cols = st.columns(2)
                for i, lk in enumerate(rep["factcheck_links"]):
                    cols[i % 2].link_button(clean_label(lk["label"]), lk["url"], width="stretch")

            with r_rep:
                a, b = st.columns(2, gap="medium")
                with a:
                    st.markdown("**Simpan hasil**")
                    st.download_button("Unduh laporan (Markdown)", report_markdown(rep, ss.report_file),
                                       file_name=f"tabayyun_{rep['analysis_id'][:8]}.md", mime="text/markdown",
                                       width="stretch")
                    slim = {**rep, "modules": [{k: x for k, x in m.items() if k != "evidence"}
                                               for m in rep["modules"]]}
                    st.download_button("Unduh data lengkap (JSON)", json.dumps(slim, indent=2, ensure_ascii=False),
                                       file_name=f"tabayyun_{rep['analysis_id'][:8]}.json",
                                       mime="application/json", width="stretch")
                with b:
                    st.markdown("**Hasil ini keliru?**")
                    reason = st.text_input("Alasan Anda (boleh dikosongkan)", key="review_reason")
                    if ss.ticket:
                        st.success(f"Permintaan tinjauan tercatat dengan nomor {ss.ticket}.")
                    elif st.button("Minta tinjauan manusia", width="stretch"):
                        r = httpx.post(f"{API_URL}/v1/report",
                                       json={"analysis_id": rep["analysis_id"], "reason": reason or "via web"},
                                       timeout=15)
                        if r.status_code == 200:
                            ss.ticket = r.json()["ticket_id"]
                            st.rerun()
                        else:
                            st.error(f"Permintaan tinjauan belum tercatat ({r.status_code}). Coba lagi.")
                    st.caption("Yang diteruskan hanya sidik jari berkas dan hasil analisis, bukan medianya.")

                st.markdown("**Bagikan hasil**")
                if t["allow_share"]:
                    st.code(f"Saya sudah memeriksa media ini dengan Fatabayyanu: {v['title'].lower()} "
                            f"(skor {pct(p)}). Tetap cek sumber aslinya, ya.", language=None)
                else:
                    st.caption("Teks berbagi tidak disediakan untuk media yang berindikasi atau masih meragukan, "
                               "agar kabar yang belum jelas tidak ikut tersebar.")

            st.caption(f"{DISCLAIMER} ID analisis {rep['analysis_id'][:12]}.")

# ============================================================================= TAB: RIWAYAT
with tab_history:
    st.markdown("Ringkasan hasil yang Anda periksa di jendela ini. Media tidak disimpan, dan riwayat hilang "
                "saat halaman ditutup.")
    if ss.history:
        st.dataframe(ss.history, width="stretch", hide_index=True)
        if st.button("Hapus riwayat"):
            ss.history, ss.report = [], None
            st.rerun()
    else:
        st.info("Belum ada media yang diperiksa. Mulai dari tab Periksa media.")

# ============================================================================= TAB: TENTANG
with tab_about:
    a, b = st.columns([1.1, 1], gap="large")
    with a:
        st.markdown(html_to_md(ABOUT_TABAYYUN))
    with b:
        st.markdown("#### Cara hasil ditentukan")
        st.markdown(
            "1. Setiap detektor menilai media: detektor wajah deepfake, detektor gambar buatan AI, detektor "
            "suara sintetis, dan metadata berkas.\n"
            "2. Nilai detektor yang memberi sinyal digabung dengan bobot.\n"
            "3. Nilai gabungan dikalibrasi agar dapat dibaca sebagai peluang.\n"
            f"4. Di bawah {TAU_LOW:.0%} berarti tidak ada indikasi, {TAU_LOW:.0%} sampai {TAU_HIGH:.0%} meragukan, "
            f"di atas {TAU_HIGH:.0%} indikasi kuat. Menuduh media asli sebagai palsu dihitung tiga kali lebih berat "
            "daripada meloloskan media palsu.\n"
            "5. Hasil selalu disertai alasan, bukti, dan tautan untuk menelusuri sumber."
        )
        st.markdown("#### Privasi")
        st.markdown(html_to_md(PRIVACY_POLICY))
        st.caption(DISCLAIMER)
