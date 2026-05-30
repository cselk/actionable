# Slim, multi-arch base — works on x86_64 and ARM (e.g. Raspberry Pi).
FROM python:3.11-slim

# Keep Python output unbuffered and skip .pyc files for cleaner containers.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install dependencies first to leverage Docker layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code.
COPY app ./app

# Default port (overridable via the PORT env var / compose).
EXPOSE 8000

# Start the API. PORT is read by config.py; uvicorn binds host/port here.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
