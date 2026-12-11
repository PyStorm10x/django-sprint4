# syntax=docker/dockerfile:1

# Образ для запуска проекта «Блогикум» в продакшене:
# Python + Gunicorn + Whitenoise (отдача статики) + драйвер PostgreSQL.
FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/blogicum

WORKDIR /app

# Системная библиотека libpq нужна драйверу psycopg (PostgreSQL).
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Сначала копируем только зависимости — этот слой кэшируется между сборками.
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Затем — исходный код приложения и скрипт запуска.
COPY blogicum/ ./blogicum/
COPY entrypoint.sh ./entrypoint.sh

# Непривилегированный пользователь и права на каталог приложения.
RUN chmod +x ./entrypoint.sh \
    && adduser --disabled-password --gecos "" appuser \
    && chown -R appuser:appuser /app
USER appuser

WORKDIR /app/blogicum

# Собираем статику на этапе сборки образа.
RUN python manage.py collectstatic --noinput

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["gunicorn", "blogicum.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--timeout", "60"]
