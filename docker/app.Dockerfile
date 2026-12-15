FROM python:3.12-slim
WORKDIR /app
COPY src/ ./
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER nobody
CMD ["python", "-m", "ukazka.aplikacia"]
