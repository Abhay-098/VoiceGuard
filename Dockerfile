FROM python:3.11.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src
COPY requirements.txt .
RUN pip install --no-cache-dir --requirement requirements.txt
COPY src/ src/
COPY data/ data/
RUN mkdir -p output
CMD ["python", "-m", "voiceguard.cli", "--input", "data/sample_calls.jsonl", "--output", "output", "--workers", "1"]
