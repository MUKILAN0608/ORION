FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    ORION_KAFKA_BOOTSTRAP=kafka:9092 \
    ORION_KAFKA_ENABLED=true \
    ORION_DISTRIBUTED_ENABLED=true \
    ORION_MCP_SERVER_ENABLED=true

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt
COPY requirements-expansion.txt /app/requirements-expansion.txt
RUN pip install --upgrade pip && pip install -r requirements.txt \
    && pip install -r requirements-expansion.txt

COPY . /app

COPY docker/backend/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
  CMD curl -sf http://localhost:8000/health || exit 1

ENTRYPOINT ["/entrypoint.sh"]
