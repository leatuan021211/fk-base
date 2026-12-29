"""Application factory. Run with: uvicorn app.main:create_app --factory"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.openapi import ContractFastAPI
from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.constants import DOCS_URL, OPENAPI_URL
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware, SecurityHeadersMiddleware
from app.db.session import create_engine, create_session_factory
from app.errors.handlers import register_exception_handlers


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or get_settings()
    configure_logging(resolved.log_level, json_lines=resolved.json_logs)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        engine = create_engine(resolved)
        app.state.session_factory = create_session_factory(engine)
        try:
            yield
        finally:
            await engine.dispose()

    app = ContractFastAPI(
        title=resolved.name,
        lifespan=lifespan,
        docs_url=DOCS_URL if resolved.docs_enabled else None,
        openapi_url=OPENAPI_URL if resolved.docs_enabled else None,
        redoc_url=None,
    )
    app.state.settings = resolved
    app.add_middleware(SecurityHeadersMiddleware, hsts=resolved.hsts_enabled)
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    app.include_router(api_router)
    return app
