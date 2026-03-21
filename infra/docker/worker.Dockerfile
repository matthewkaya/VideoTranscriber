FROM python:3.12-slim

WORKDIR /app

COPY apps/worker /app

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

CMD ["celery", "-A", "worker.celery_app:celery_app", "worker", "--loglevel=INFO"]
