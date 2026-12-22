FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
COPY pyproject.toml README.md ./
RUN pip install --no-cache-dir .
COPY app ./app
COPY data ./data
CMD ["uvicorn", "app.services.orders.main:app", "--host", "0.0.0.0", "--port", "8001"]
