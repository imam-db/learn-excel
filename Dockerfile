# Image aplikasi Belajar Excel 365. Dipakai Cloudflare Containers (docs/specs/cloudflare.md, ADR 0009)
# dan opsi VPS + Docker Compose (docs/specs/deploy.md). Di Cloudflare, Worker mengisi DB_DRIVER=d1.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    APP_ENV=produksi \
    APP_DB=/data/app.db \
    PORT=8000

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app
COPY grader ./grader
COPY content ./content
COPY migrations ./migrations
COPY locales ./locales
COPY scripts/cadangkan_db.py ./scripts/

# Jalan sebagai pengguna biasa; database di volume /data.
RUN useradd --system --uid 10001 --home-dir /app aplikasi \
    && mkdir -p /data && chown aplikasi /data
USER aplikasi
VOLUME ["/data"]
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"PORT\",\"8000\")}/healthz', timeout=4)"

# Satu worker: pembatas laju di memori (dan SQLite pada opsi VPS) dirancang untuk satu proses.
# --proxy-headers: IP pengguna dibaca dari X-Forwarded-For yang dikirim reverse proxy/host.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips=${FORWARDED_ALLOW_IPS:-*} --no-server-header"]
