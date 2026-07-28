from collections.abc import AsyncIterator

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from memora.api import get_readiness_checker
from memora.main import create_app


class ReadyChecker:
    async def check(self) -> dict[str, str]:
        return {"database": "ready", "redis": "ready"}


class FailingChecker:
    async def check(self) -> dict[str, str]:
        raise ConnectionError("unavailable")


@pytest.fixture
def app() -> FastAPI:
    app = create_app()
    app.dependency_overrides[get_readiness_checker] = ReadyChecker
    return app


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client


async def test_health_is_live(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_ready_checks_dependencies(client: AsyncClient) -> None:
    response = await client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "dependencies": {"database": "ready", "redis": "ready"},
    }


async def test_ready_returns_503_when_dependency_fails(client: AsyncClient, app: FastAPI) -> None:
    app.dependency_overrides[get_readiness_checker] = FailingChecker
    response = await client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "Required infrastructure is unavailable"}
