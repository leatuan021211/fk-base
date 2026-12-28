"""Protocol-level behaviour shared by every route: error envelope, languages, trace ids.

Most tests here run against an app whose database is unreachable, so they need no
PostgreSQL; only the readiness happy path uses the real database.
"""

from collections.abc import AsyncIterator
from http import HTTPStatus
from typing import Annotated

import pytest
from fastapi import APIRouter, FastAPI, Query
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import DBAPIError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.exceptions import HTTPException

from app.core.config import Environment, Settings
from app.main import create_app

UNREACHABLE_DATABASE = "postgresql+asyncpg://nobody:nothing@127.0.0.1:1/none"
PROBLEM_JSON = "application/problem+json"
BASE_URL = "http://testserver"


class ProbeBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=5)


def probe_router() -> APIRouter:
    router = APIRouter(prefix="/probe")

    @router.post("/body")
    async def body(payload: ProbeBody) -> ProbeBody:
        return payload

    @router.get("/query")
    async def query(size: Annotated[int, Query(ge=1, le=10)]) -> int:
        return size

    @router.get("/boom")
    async def boom() -> None:
        raise RuntimeError

    @router.get("/status/{code}")
    async def status(code: int) -> None:
        raise HTTPException(status_code=code)

    @router.get("/db")
    async def db() -> None:
        raise DBAPIError("SELECT 1", {}, Exception("driver"))  # type: ignore[arg-type]

    @router.get("/pool")
    async def pool() -> None:
        raise PoolTimeoutError

    @router.get("/connection")
    async def connection() -> None:
        raise ConnectionRefusedError

    return router


@pytest.fixture
async def offline_client() -> AsyncIterator[AsyncClient]:
    app: FastAPI = create_app(
        Settings(database_url=UNREACHABLE_DATABASE, environment=Environment.TEST)
    )
    app.include_router(probe_router())
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with (
        app.router.lifespan_context(app),
        AsyncClient(transport=transport, base_url=BASE_URL) as client,
    ):
        yield client


class TestHealth:
    async def test_should_report_ok_when_process_is_alive(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.get("/health/live")
        assert response.status_code == HTTPStatus.OK
        assert response.json() == {"status": "ok"}

    async def test_should_report_ready_when_database_answers(self, client: AsyncClient) -> None:
        response = await client.get("/health/ready")
        assert response.status_code == HTTPStatus.OK

    async def test_should_return_database_unavailable_when_database_is_down(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.get("/health/ready")
        assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
        assert response.json()["code"] == "DATABASE_UNAVAILABLE"


class TestErrorEnvelope:
    async def test_should_return_problem_json_when_route_does_not_exist(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.get("/nowhere")
        body = response.json()
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert response.headers["content-type"] == PROBLEM_JSON
        assert body["code"] == "ROUTE_NOT_FOUND"
        assert body["instance"] == "/nowhere"
        assert body["type"].endswith("/route-not-found")
        assert body["trace_id"] == response.headers["x-request-id"]

    @pytest.mark.parametrize(
        ("language", "fragment"), [("vi-VN,vi;q=0.9", "không tồn tại"), ("en", "does not exist")]
    )
    async def test_should_translate_message_when_language_is_requested(
        self, offline_client: AsyncClient, language: str, fragment: str
    ) -> None:
        response = await offline_client.get("/nowhere", headers={"Accept-Language": language})
        assert fragment in response.json()["detail"]
        assert response.headers["content-language"] == language[:2]

    async def test_should_echo_request_id_when_caller_sends_a_safe_one(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.get("/health/live", headers={"X-Request-ID": "abc-12345"})
        assert response.headers["x-request-id"] == "abc-12345"

    async def test_should_send_security_headers_when_any_route_answers(
        self, offline_client: AsyncClient
    ) -> None:
        for path in ("/health/live", "/no-such-route"):
            response = await offline_client.get(path)
            assert response.headers["x-content-type-options"] == "nosniff"
            assert response.headers["x-frame-options"] == "DENY"
            assert response.headers["referrer-policy"] == "no-referrer"
            assert response.headers["cache-control"] == "no-store"

    async def test_should_list_allowed_methods_when_method_is_not_allowed(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.delete("/health/live")
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED
        assert response.json()["code"] == "METHOD_NOT_ALLOWED"
        assert "GET" in response.headers["allow"]

    @pytest.mark.parametrize(
        ("status", "code"),
        [
            (HTTPStatus.UNAUTHORIZED, "AUTHENTICATION_REQUIRED"),
            (HTTPStatus.FORBIDDEN, "ACCESS_DENIED"),
            (HTTPStatus.IM_A_TEAPOT, "HTTP_ERROR"),
        ],
    )
    async def test_should_map_framework_status_when_http_exception_is_raised(
        self, offline_client: AsyncClient, status: HTTPStatus, code: str
    ) -> None:
        response = await offline_client.get(f"/probe/status/{status.value}")
        assert (response.status_code, response.json()["code"]) == (status, code)

    @pytest.mark.parametrize(
        ("path", "status", "code"),
        [
            ("/probe/boom", HTTPStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR"),
            ("/probe/db", HTTPStatus.INTERNAL_SERVER_ERROR, "DATABASE_ERROR"),
            ("/probe/pool", HTTPStatus.SERVICE_UNAVAILABLE, "DATABASE_BUSY"),
            ("/probe/connection", HTTPStatus.SERVICE_UNAVAILABLE, "DATABASE_UNAVAILABLE"),
        ],
    )
    async def test_should_hide_internals_when_server_side_failure_happens(
        self, offline_client: AsyncClient, path: str, status: HTTPStatus, code: str
    ) -> None:
        response = await offline_client.get(path)
        body = response.json()
        assert (response.status_code, body["code"]) == (status, code)
        assert "Traceback" not in response.text
        assert body["trace_id"]


class TestValidationErrors:
    async def test_should_return_malformed_body_when_json_is_broken(
        self, offline_client: AsyncClient
    ) -> None:
        response = await offline_client.post(
            "/probe/body", content=b"{not json", headers={"Content-Type": "application/json"}
        )
        assert (response.status_code, response.json()["code"]) == (
            HTTPStatus.BAD_REQUEST,
            "MALFORMED_BODY",
        )

    @pytest.mark.parametrize(
        ("payload", "field", "code"),
        [
            ({}, "body.name", "FIELD_REQUIRED"),
            ({"name": "a"}, "body.name", "TEXT_TOO_SHORT"),
            ({"name": "abcdefgh"}, "body.name", "TEXT_TOO_LONG"),
            ({"name": 12}, "body.name", "NOT_A_STRING"),
            ({"name": "ok", "extra": 1}, "body.extra", "FIELD_UNKNOWN"),
        ],
    )
    async def test_should_return_one_code_per_field_when_body_is_invalid(
        self, offline_client: AsyncClient, payload: dict[str, object], field: str, code: str
    ) -> None:
        response = await offline_client.post("/probe/body", json=payload)
        body = response.json()
        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
        assert body["code"] == "INVALID_REQUEST"
        assert {"field": field, "code": code} == {
            key: body["errors"][0][key] for key in ("field", "code")
        }

    @pytest.mark.parametrize(
        ("size", "code"),
        [("0", "NUMBER_BELOW_MINIMUM"), ("11", "NUMBER_ABOVE_MAXIMUM"), ("x", "NOT_AN_INTEGER")],
    )
    async def test_should_return_field_code_when_query_parameter_is_invalid(
        self, offline_client: AsyncClient, size: str, code: str
    ) -> None:
        response = await offline_client.get("/probe/query", params={"size": size})
        assert response.json()["errors"][0]["code"] == code


class TestOpenApiContract:
    async def test_should_document_errors_as_problem_json_when_contract_is_read(
        self, offline_client: AsyncClient
    ) -> None:
        contract = (await offline_client.get("/openapi.json")).json()
        replies = contract["paths"]["/health/ready"]["get"]["responses"]
        assert set(replies["200"]["content"]) == {"application/json"}
        assert set(replies["503"]["content"]) == {PROBLEM_JSON}
