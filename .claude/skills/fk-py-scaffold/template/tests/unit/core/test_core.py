import json
import logging
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from app.api.pagination import Page, page_request
from app.core.config import Environment, Settings
from app.core.constants import HSTS_HEADER, NO_TRACE_ID, SECURITY_HEADERS
from app.core.i18n import Language, negotiate_language
from app.core.logging import JsonFormatter, TraceIdFilter, configure_logging, trace_id_var
from app.core.middleware import (
    RequestContextMiddleware,
    SecurityHeadersMiddleware,
    incoming_request_id,
)
from app.core.pagination import PageRequest

VALID_URL = "postgresql+asyncpg://user:pass@localhost:5432/db"


class TestNegotiateLanguage:
    @pytest.mark.parametrize("header", [None, ""])
    def test_should_return_default_when_header_is_empty(self, header: str | None) -> None:
        assert negotiate_language(header, Language.VI) is Language.VI

    @pytest.mark.parametrize(
        ("header", "expected"),
        [
            ("vi", Language.VI),
            ("vi-VN,vi;q=0.9,en;q=0.8", Language.VI),
            ("fr;q=1.0, en;q=0.5", Language.EN),
            ("en;q=0.2, vi;q=0.9", Language.VI),
            ("EN-us", Language.EN),
            ("vi;level=1", Language.VI),
        ],
    )
    def test_should_pick_best_supported_language_when_header_lists_several(
        self, header: str, expected: Language
    ) -> None:
        assert negotiate_language(header, Language.EN) is expected

    @pytest.mark.parametrize("header", ["fr, de", "vi;q=0", "vi;q=abc"])
    def test_should_fall_back_to_default_when_no_language_is_acceptable(self, header: str) -> None:
        assert negotiate_language(header, Language.EN) is Language.EN


class TestSettings:
    def test_should_reject_database_url_when_driver_is_not_asyncpg(self) -> None:
        with pytest.raises(ValidationError):
            Settings(database_url="postgresql://user@localhost/db")

    @pytest.mark.parametrize(
        ("environment", "expected"),
        [(Environment.PRODUCTION, True), (Environment.LOCAL, False)],
    )
    def test_should_enable_hsts_only_when_environment_is_production(
        self, environment: Environment, expected: bool
    ) -> None:
        settings = Settings(database_url=VALID_URL, environment=environment)
        assert settings.hsts_enabled is expected

    @pytest.mark.parametrize(
        ("environment", "expected"),
        [(Environment.LOCAL, True), (Environment.TEST, True), (Environment.PRODUCTION, False)],
    )
    def test_should_enable_docs_when_environment_is_not_production(
        self, environment: Environment, expected: bool
    ) -> None:
        settings = Settings(database_url=VALID_URL, environment=environment)
        assert settings.docs_enabled is expected


class TestPagination:
    @pytest.mark.parametrize(("page", "size", "offset"), [(1, 20, 0), (2, 20, 20), (3, 7, 14)])
    def test_should_compute_offset_when_page_and_size_are_given(
        self, page: int, size: int, offset: int
    ) -> None:
        assert PageRequest(page=page, size=size).offset == offset

    @pytest.mark.parametrize(("total", "pages"), [(0, 0), (1, 1), (20, 1), (21, 2)])
    def test_should_count_pages_when_building_a_page(self, total: int, pages: int) -> None:
        page = Page[int].of([], total, page_request(page=1, size=20))
        assert page.pages == pages


class TestRequestContextMiddleware:
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            ("abcd-1234-efgh", "abcd-1234-efgh"),
            ("short", None),
            ("has spaces in it", None),
            ("x" * 65, None),
            (None, None),
        ],
    )
    def test_should_reuse_request_id_only_when_it_is_safe(
        self, value: str | None, expected: str | None
    ) -> None:
        headers = [] if value is None else [(b"x-request-id", value.encode())]
        assert incoming_request_id({"type": "http", "headers": headers}) == expected

    async def test_should_pass_through_when_scope_is_not_http(self) -> None:
        inner = AsyncMock()
        scope = {"type": "lifespan"}
        await RequestContextMiddleware(inner)(scope, AsyncMock(), AsyncMock())
        inner.assert_awaited_once()
        assert "state" not in scope


async def _response_headers(middleware_app: SecurityHeadersMiddleware) -> dict[str, str]:
    sent: list[dict[str, object]] = []

    async def send(message: dict[str, object]) -> None:
        sent.append(message)

    await middleware_app({"type": "http"}, AsyncMock(), send)
    raw = sent[0]["headers"]
    assert isinstance(raw, list)
    return {name.decode(): value.decode() for name, value in raw}


def _app_that_sets(headers: list[tuple[bytes, bytes]]) -> AsyncMock:
    async def inner(_scope: object, _receive: object, send: AsyncMock) -> None:
        await send({"type": "http.response.start", "status": 200, "headers": list(headers)})

    return AsyncMock(side_effect=inner)


class TestSecurityHeadersMiddleware:
    async def test_should_add_every_security_header_when_route_sets_none(self) -> None:
        headers = await _response_headers(SecurityHeadersMiddleware(_app_that_sets([])))
        for name, value in SECURITY_HEADERS:
            assert headers[name.lower()] == value
        assert HSTS_HEADER.lower() not in headers

    async def test_should_add_hsts_when_enabled(self) -> None:
        headers = await _response_headers(SecurityHeadersMiddleware(_app_that_sets([]), hsts=True))
        assert headers[HSTS_HEADER.lower()].startswith("max-age=")

    async def test_should_keep_route_value_when_route_already_set_the_header(self) -> None:
        inner = _app_that_sets([(b"cache-control", b"public, max-age=60")])
        headers = await _response_headers(SecurityHeadersMiddleware(inner))
        assert headers["cache-control"] == "public, max-age=60"

    async def test_should_pass_through_when_scope_is_not_http(self) -> None:
        inner = AsyncMock()
        await SecurityHeadersMiddleware(inner)({"type": "lifespan"}, AsyncMock(), AsyncMock())
        inner.assert_awaited_once()


def _record(message: str = "hello") -> logging.LogRecord:
    return logging.LogRecord("app.test", logging.INFO, __file__, 1, message, None, None)


class TestLogging:
    def test_should_tag_record_with_placeholder_when_no_request_is_active(self) -> None:
        record = _record()
        assert TraceIdFilter().filter(record) is True
        assert record.trace_id == NO_TRACE_ID

    def test_should_tag_record_with_trace_id_when_request_is_active(self) -> None:
        token = trace_id_var.set("abcd-1234-efgh")
        try:
            record = _record()
            TraceIdFilter().filter(record)
        finally:
            trace_id_var.reset(token)
        assert record.trace_id == "abcd-1234-efgh"

    def test_should_write_one_json_object_when_formatting_for_production(self) -> None:
        record = _record("xin chào")
        TraceIdFilter().filter(record)
        entry = json.loads(JsonFormatter().format(record))
        assert entry["message"] == "xin chào"
        assert entry["level"] == "INFO"
        assert entry["trace_id"] == NO_TRACE_ID
        assert "exception" not in entry

    def test_should_include_traceback_when_record_has_exception(self) -> None:
        error = ValueError("boom")
        record = logging.LogRecord(
            "app.test", logging.ERROR, __file__, 1, "failed", None, (ValueError, error, None)
        )
        entry = json.loads(JsonFormatter().format(record))
        assert "ValueError: boom" in entry["exception"]

    @pytest.mark.parametrize("json_lines", [True, False])
    def test_should_install_one_trace_aware_handler_when_configured(self, json_lines: bool) -> None:
        root = logging.getLogger()
        saved = root.handlers[:], root.level
        try:
            configure_logging("debug", json_lines=json_lines)
            (handler,) = root.handlers
            assert any(isinstance(f, TraceIdFilter) for f in handler.filters)
            assert isinstance(handler.formatter, JsonFormatter) is json_lines
            assert root.level == logging.DEBUG
        finally:
            root.handlers[:] = saved[0]
            root.setLevel(saved[1])

    async def test_should_reset_trace_id_when_request_finishes(self) -> None:
        seen: list[str] = []

        async def inner(_scope: object, _receive: object, _send: object) -> None:
            seen.append(trace_id_var.get())

        scope = {"type": "http", "headers": [(b"x-request-id", b"abcd-1234-efgh")]}
        await RequestContextMiddleware(inner)(scope, AsyncMock(), AsyncMock())
        assert seen == ["abcd-1234-efgh"]
        assert trace_id_var.get() == NO_TRACE_ID

    @pytest.mark.parametrize(
        ("environment", "expected"),
        [(Environment.PRODUCTION, True), (Environment.LOCAL, False)],
    )
    def test_should_use_json_logs_only_when_environment_is_production(
        self, environment: Environment, expected: bool
    ) -> None:
        settings = Settings(environment=environment, database_url=VALID_URL)
        assert settings.json_logs is expected
