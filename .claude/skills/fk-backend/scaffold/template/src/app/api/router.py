"""Root router. fk-backend/feature adds one import and one include per feature at its markers."""

from fastapi import APIRouter

from app.api import health
from app.core.constants import API_V1_PREFIX

# [fk-py-feature] feature router imports

api_router = APIRouter()
api_router.include_router(health.router)

v1_router = APIRouter(prefix=API_V1_PREFIX)
# [fk-py-feature] feature routers
api_router.include_router(v1_router)
