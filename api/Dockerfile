FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml README.md ./
COPY sigesguarda_api/ sigesguarda_api/
RUN pip install --no-cache-dir --no-deps .

EXPOSE 8000
CMD ["uvicorn", "sigesguarda_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
