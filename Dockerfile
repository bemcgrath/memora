FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN addgroup --system memora && adduser --system --ingroup memora memora
COPY pyproject.toml README.md ./
COPY src ./src
COPY alembic.ini ./
COPY migrations ./migrations
RUN pip install --no-cache-dir .
USER memora
EXPOSE 8000
CMD ["uvicorn", "memora.main:app", "--host", "0.0.0.0", "--port", "8000"]

