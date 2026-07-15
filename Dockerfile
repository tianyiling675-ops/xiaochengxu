FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

COPY services/chart-api/requirements.txt /app/requirements.txt
RUN python -m pip install --upgrade pip \
    && pip install -r /app/requirements.txt \
    && pip install "pysweph>=2.10.3.5" "pytz>=2024.1" \
    && pip install "dashaflow>=0.3" --no-deps \
    && pip install "PyJHora==4.8.6"

COPY services/chart-api /app/services/chart-api
COPY vendor/vedic-calculator /app/vendor/vedic-calculator
COPY data/location_catalog.json /app/data/location_catalog.json

WORKDIR /app/services/chart-api
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
