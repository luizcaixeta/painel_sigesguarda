FROM python:3.15-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY sigesguarda_api/ sigesguarda_api/

RUN pip install .

EXPOSE 8000
CMD uvicorn --host 0.0.0.0 sigesguarda_api.main:app
