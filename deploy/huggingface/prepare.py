"""Rakit folder siap-unggah untuk Hugging Face Spaces di build/hf-space/.

Jalankan dari akar proyek:  python deploy/huggingface/prepare.py
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "hf-space"
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info")

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

for name in ("src", "evaluation", ".streamlit"):
    if (ROOT / name).exists():
        shutil.copytree(ROOT / name, OUT / name, ignore=IGNORE)
for name in ("requirements.txt", "LICENSE"):
    shutil.copy(ROOT / name, OUT / name)
for name in ("Dockerfile", "start.sh", "README.md"):
    shutil.copy(Path(__file__).parent / name, OUT / name)
# start.sh harus berakhiran LF agar bisa dijalankan di Linux
sh = OUT / "start.sh"
sh.write_bytes(sh.read_bytes().replace(b"\r\n", b"\n"))

print(f"Siap diunggah: {OUT}")
