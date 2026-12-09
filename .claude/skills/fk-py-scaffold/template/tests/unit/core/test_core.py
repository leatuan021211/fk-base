from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from app.api.pagination import Page, page_request
from app.core.config import Environment, Settings
from app.core.i18n import Language, negotiate_language
from app.core.middleware import RequestContextMiddleware, incoming_request_id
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
