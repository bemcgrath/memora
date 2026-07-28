# Memora

Memora is a governance and observability layer for persistent AI memory. This repository currently
contains **Phase 0 only**: the service foundation and its infrastructure. Memory-domain behavior,
authentication, provider integrations, and a frontend are intentionally deferred.

## Prerequisites

- Docker with Docker Compose v2
- GNU Make
- For host-side development: Python 3.12

## Start and verify the stack

```bash
cp .env.example .env
make up
make migrate
curl --fail http://localhost:8000/health
curl --fail http://localhost:8000/ready
```

Expected endpoint responses are `{"status":"ok"}` and a readiness response identifying PostgreSQL
and Redis as ready. Stop and remove the containers with `make down`. Named database and Redis
volumes are retained.

## Local development

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
```

The example environment targets Compose service names. When running the API directly, change
`postgres` and `redis` in `.env` to `localhost`.

Run the complete local quality gate:

```bash
make format
make lint
make test
```

Run each verification command explicitly:

```bash
docker compose config
docker compose up --build -d
docker compose ps
curl --fail http://localhost:8000/health
curl --fail http://localhost:8000/ready
docker compose run --rm api alembic upgrade head
ruff format --check .
ruff check .
mypy src
pytest
docker compose down
```

## Architecture

- FastAPI exposes thin liveness and readiness handlers.
- The readiness service checks PostgreSQL through SQLAlchemy's async engine and Redis through its
  async client; FastAPI dependency injection makes this behavior independently testable.
- Configuration is environment-based and validated by Pydantic Settings.
- Structlog emits UTC-timestamped JSON request events with request IDs, duration, and outcome.
- Alembic's initial migration enables pgvector; no domain tables are introduced in Phase 0.
- Dramatiq is configured with Redis in a separate worker process. No domain tasks exist yet.

The Compose credentials are local development defaults, not production secrets. Override all
credentials and deployment settings outside source control for non-local environments.
