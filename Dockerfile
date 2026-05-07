FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=80 \
    WEB_CONCURRENCY=2

WORKDIR /srv

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . .

RUN SECRET_KEY=build-only DEBUG=1 DJANGO_SETTINGS_MODULE=fleetcommand.settings \
    python manage.py collectstatic --noinput

EXPOSE 80
# uvicorn (not hypercorn) so the image runs on sandboxes that block
# POSIX semaphores (Leapcell, some serverless runtimes). Scale
# horizontally via instance count, keep workers=1 per instance.
CMD ["sh", "-c", "uvicorn fleetcommand.asgi:application --host 0.0.0.0 --port ${PORT} --workers 1"]
