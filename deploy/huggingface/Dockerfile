# Image untuk Hugging Face Spaces (Docker SDK): API + web dalam satu container.
# Hanya port 7860 yang dibuka ke publik; API berjalan di 127.0.0.1:8000 di dalam container.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/user HF_HOME=/home/user/models PYTHONPATH=/home/user/app/src \
    FTB_DEVICE=cpu FTB_API_URL=http://127.0.0.1:8000

RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Spaces menjalankan container sebagai uid 1000
RUN useradd -m -u 1000 user
USER user
WORKDIR /home/user/app

RUN pip install --user torch torchaudio --index-url https://download.pytorch.org/whl/cpu
COPY --chown=user requirements.txt .
RUN pip install --user -r requirements.txt

# Unduh ketiga model saat build agar permintaan pertama tidak menunggu unduhan
RUN python -c "from huggingface_hub import snapshot_download as d; \
[d(m) for m in ('prithivMLmods/Deep-Fake-Detector-v2-Model', 'Organika/sdxl-detector', 'abhishtagatya/wav2vec2-base-960h-itw-deepfake')]"

COPY --chown=user . .
RUN mkdir -p data .tmp_media && chmod +x start.sh

EXPOSE 7860
CMD ["./start.sh"]
