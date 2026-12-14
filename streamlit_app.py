"""Entrypoint untuk Streamlit Community Cloud.

Streamlit Cloud hanya menjalankan satu aplikasi Streamlit, jadi API Fatabayyanu dijalankan
di thread latar (127.0.0.1, port kosong acak, tidak terbuka ke publik) lalu web dijalankan seperti biasa.
Secara lokal tetap bisa memakai cara biasa: jalankan API, lalu web_app.py.
"""

from __future__ import annotations

import os
import runpy
import socket
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

import httpx  # noqa: E402
import streamlit as st  # noqa: E402


def _api_ok(url: str) -> bool:
    try:
        r = httpx.get(f"{url}/v1/health", timeout=2)
        return r.status_code == 200 and "models" in r.text
    except Exception:
        return False


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@st.cache_resource(show_spinner=False)
def start_api() -> str:
    """Jalankan API sekali per proses server (dibagi semua pengunjung); kembalikan URL-nya."""
    configured = os.getenv("FTB_API_URL")
    if configured and _api_ok(configured):  # API terpisah sudah berjalan
        return configured
    import uvicorn

    from fatabayyanu.api import create_app

    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(create_app(), host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True, name="fatabayyanu-api").start()
    url = f"http://127.0.0.1:{port}"
    for _ in range(900):  # unduh + muat model pada start pertama bisa beberapa menit
        if _api_ok(url):
            break
        time.sleep(1)
    return url


os.environ["FTB_API_URL"] = start_api()
runpy.run_path(str(ROOT / "src" / "fatabayyanu" / "channels" / "web_app.py"), run_name="__main__")
