# Memora

Memory governance for AI agents.

Memora detects stale, duplicate, contradictory, superseded, and policy-violating memories before they degrade agent behavior. It is designed as an independent governance and observability layer over existing memory stores.

## Status

MVP specification and Phase 0 implementation planning.

## Product specification

The complete PRD is organized under [`docs/prd/`](docs/prd/README.md). Codex and other coding agents should read [`AGENTS.md`](AGENTS.md) before making changes.

## Initial implementation scope

Phase 0 establishes the repository foundation only:

- Python 3.12
- FastAPI
- PostgreSQL 16 with pgvector
- Redis and Dramatiq
- Async SQLAlchemy 2 and Alembic
- Structured logging
- Docker Compose
- Health and readiness endpoints
- Ruff, mypy, and pytest

Memory-domain features are explicitly deferred until Phase 0 passes its acceptance criteria.
