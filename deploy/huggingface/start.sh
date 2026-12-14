#!/bin/sh
set -e
# Rahasia HMAC untuk anonimisasi ID pengguna. Isi FTB_USER_HASH_SECRET di Settings > Secrets
# pada Space; tanpa itu dibuat acak sekali per start (ID anonim berubah tiap restart).
if [ -z "$FTB_USER_HASH_SECRET" ]; then
  FTB_USER_HASH_SECRET=$(python -c "import secrets; print(secrets.token_hex(32))")
  export FTB_USER_HASH_SECRET
  echo "PERINGATAN: FTB_USER_HASH_SECRET belum diisi, memakai nilai acak sementara."
fi

python -m fatabayyanu.api &

# Tunggu API siap (model dimuat) sebelum web dibuka
python - <<'PY'
import time, urllib.request
for _ in range(180):
    try:
        urllib.request.urlopen("http://127.0.0.1:8000/v1/health", timeout=2)
        break
    except Exception:
        time.sleep(2)
PY

# XSRF/CORS dimatikan karena Spaces menampilkan app di dalam iframe;
# tanpa ini unggah berkas ditolak (403).
exec python -m streamlit run src/fatabayyanu/channels/web_app.py \
  --server.port 7860 --server.address 0.0.0.0 --server.headless true \
  --server.enableXsrfProtection false --server.enableCORS false
