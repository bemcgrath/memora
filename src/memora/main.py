from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from time import perf_counter
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request, Response
from redis.asyncio import Redis
from starlette.middleware.base import RequestResponseEndpoint

from memora.api import router
from memora.config import get_settings
from memora.db import create_database_engine
from memora.logging import configure_logging
from memora.readiness import InfrastructureReadinessChecker


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_database_engine(settings)
    redis = Redis.from_url(str(settings.redis_url), decode_responses=True)
    app.state.readiness_checker = InfrastructureReadinessChecker(engine, redis)
    try:
        yield
    finally:
        await redis.aclose()
        await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Memora", version="0.1.0", lifespan=lifespan)
    app.include_router(router)

    @app.middleware("http")
    async def log_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
        started = perf_counter()
        request_id = request.headers.get("x-request-id", str(uuid4()))
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        structlog.get_logger().info(
            "request_completed",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round((perf_counter() - started) * 1000, 2),
            outcome="success" if response.status_code < 500 else "error",
        )
        return response

    return app


app = create_app()
