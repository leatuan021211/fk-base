from http import HTTPStatus
from types import SimpleNamespace

import pytest
from fastapi import Request

from app.core.config import Environment, Settings, get_settings
from app.errors.handlers import (
    handle_app_error,
    handle_database_error,
    handle_http_exception,
    handle_request_validation,
    trace_id_of,
)

DATABASE_URL = "postgresql+asyncpg://user:pass@localhost:5432/db"


@pytest.fixture
def request_without_trace() -> Request:
    settings = Settings(database_url=DATABASE_URL, environment=Environment.TEST)
    app = SimpleNamespace(state=SimpleNamespace(settings=settings))
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/x",
        "headers": [],
        "query_string": b"",
        "app": app,
    }
    return Request(scope)


class TestHandlersWithForeignExceptions:
    @pytest.mark.parametrize(
        "handler",
        [handle_app_error, handle_http_exception, handle_database_error],
    )
    async def test_should_answer_internal_error_when_exception_type_is_unexpected(
        self, request_without_trace: Request, handler
    ) -> None:
        response = await handler(request_without_trace, RuntimeError())
        assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR

    async def test_should_treat_as_empty_when_validation_exception_is_foreign(
        self, request_without_trace: Request
    ) -> None:
        response = await handle_request_validation(request_without_trace, RuntimeError())
        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    def test_should_generate_trace_id_when_middleware_did_not_run(
        self, request_without_trace: Request
    ) -> None:
        assert len(trace_id_of(request_without_trace)) > 0


class TestGetSettings:
    def test_should_read_environment_when_settings_are_requested(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("APP_DATABASE_URL", DATABASE_URL)
        get_settings.cache_clear()
        try:
            assert get_settings().database_url == DATABASE_URL
        finally:
            get_settings.cache_clear()
