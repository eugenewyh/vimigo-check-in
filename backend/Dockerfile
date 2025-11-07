FROM mcr.microsoft.com/playwright/python:v1.48.0-jammy

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Playwright base image includes Chromium, but ensure binaries are up to date
RUN playwright install --with-deps chromium

# Copy application code
COPY . .

ENV PYTHONUNBUFFERED=1

# Create data directory for history logs
RUN mkdir -p /app/data

# Railway provides PORT environment variable, use it if available
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
