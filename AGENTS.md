# Codex instructions for Memora

## Source of truth

- Read `docs/PRD.md` before implementation.
- Implement one phase at a time.
- Current authorized scope: **Phase 0 only**.
- Do not add memory-domain features, authentication, or a frontend during Phase 0.

## Architecture constraints

- Python 3.12.
- Async FastAPI, SQLAlchemy 2, Pydantic v2.
- PostgreSQL 16 with pgvector.
- Redis with Dramatiq for background work.
- Alembic migrations.
- Provider-specific LLM and embedding code must remain behind adapters.
- API handlers remain thin; business logic belongs in services/domain modules.
- No model response may mutate persistent state directly.
- UTC timestamps only.
- No secrets in source control.

## Quality gates

Before declaring a task complete, run:

```bash
make format
make lint
make test
```

Phase 0 is complete only when:

1. `docker compose up --build` starts API, PostgreSQL/pgvector, Redis, and worker.
2. `/health` reports the process is alive.
3. `/ready` verifies required infrastructure dependencies.
4. Alembic is configured and migrations run.
5. Tests require no external API keys.
6. README documents setup and verification commands.

## Required Phase 0 deliverables

- Repository structure
- `pyproject.toml`
- FastAPI application
- Environment-based configuration
- Async database session
- PostgreSQL/pgvector initialization
- Redis configuration
- Dramatiq worker
- Alembic setup
- Structured logging
- `/health` and `/ready`
- Dockerfile and Docker Compose
- `.env.example`
- Initial tests
- Makefile commands: `up`, `down`, `migrate`, `test`, `lint`, `format`

## Working method

- Make small, reviewable commits.
- Add tests with each behavior.
- Document assumptions rather than silently expanding scope.
- Finish each task with the files changed and exact verification commands.
