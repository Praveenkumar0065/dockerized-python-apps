FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5002

WORKDIR /app

COPY guessing_app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY guessing_app/app.py ./app.py

RUN useradd --create-home appuser
USER appuser

EXPOSE 5002

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5002/health')" || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5002", "--workers", "2", "app:app"]
