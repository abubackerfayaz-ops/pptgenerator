FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py .

ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV STORAGE_PATH=/app/storage

RUN mkdir -p /app/storage/exports

EXPOSE 8000

# PORT is set by Render/Railway/Fly; default 8000 for local Docker
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2"]
