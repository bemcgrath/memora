from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from memora.readiness import ReadinessChecker

router = APIRouter()


class HealthResponse(BaseModel):
    status: str


class ReadyResponse(BaseModel):
    status: str
    dependencies: dict[str, str]


def get_readiness_checker(request: Request) -> ReadinessChecker:
    return request.app.state.readiness_checker  # type: ignore[no-any-return]


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/ready", response_model=ReadyResponse)
async def ready(
    checker: Annotated[ReadinessChecker, Depends(get_readiness_checker)],
) -> ReadyResponse:
    try:
        dependencies = await checker.check()
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Required infrastructure is unavailable",
        ) from exc
    return ReadyResponse(status="ready", dependencies=dependencies)
