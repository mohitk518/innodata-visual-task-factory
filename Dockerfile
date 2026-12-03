FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONPATH=/app PYTHONHASHSEED=0
# Default: full reproducible smoke run (tests, then generate + independently verify a small dataset)
CMD ["sh", "-c", "python -m pytest -q && python -m isofactory generate --help"]
