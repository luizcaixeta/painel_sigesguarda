FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1 \
    SIGESGUARDA_DATA_DIR=/data

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml ./
COPY src/ src/
RUN pip install --no-cache-dir --no-deps .

ENTRYPOINT ["python", "-m"]
