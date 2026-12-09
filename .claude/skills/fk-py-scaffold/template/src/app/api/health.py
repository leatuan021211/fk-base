"""Liveness (process is up) and readiness (database answers) probes."""

from enum import StrEnum
from typing import Final

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text

from app.api.dependencies import SessionDep
from app.core.constants import HEALTH_PREFIX, HEALTH_TAG, READINESS_QUERY
from app.errors.common import DatabaseUnavailableError
from app.errors.responses import error_responses

LIVE_PATH: Final = "/live"
READY_PATH: Final = "/ready"


class HealthStatus(StrEnum):
    OK = "ok"


class HealthRead(BaseModel):
    status: HealthStatus


router = APIRouter(prefix=HEALTH_PREFIX, tags=[HEALTH_TAG])


@router.get(LIVE_PATH)
async def live() -> HealthRead:
    return HealthRead(status=HealthStatus.OK)


@router.get(READY_PATH, responses=error_responses(DatabaseUnavailableError))
async def ready(session: SessionDep) -> HealthRead:
    await session.execute(text(READINESS_QUERY))
    return HealthRead(status=HealthStatus.OK)
