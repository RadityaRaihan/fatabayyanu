FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HF_HOME=/models PYTHONPATH=/app/src

RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
# Versi CPU agar image kecil; untuk GPU gunakan base image nvidia/cuda dan index cu128.
RUN pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src ./src
COPY evaluation ./evaluation

RUN useradd -m appuser && mkdir -p /models /app/data /app/.tmp_media && chown -R appuser /models /app
USER appuser

EXPOSE 8000 8501
CMD ["python", "-m", "fatabayyanu.api"]
