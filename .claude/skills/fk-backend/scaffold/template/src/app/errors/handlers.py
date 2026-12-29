"""Exception handlers: every failure becomes one problem+json response with its own code."""

import logging
import uuid
from collections.abc import Mapping
from http import HTTPStatus
from typing import Final

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import Settings
from app.core.constants import (
    ACCEPT_LANGUAGE_HEADER,
    CONTENT_LANGUAGE_HEADER,
    PROBLEM_JSON_MEDIA_TYPE,
    REQUEST_ID_HEADER,
    TRACE_ID_STATE_KEY,
)
from app.core.i18n import Language, negotiate_language
from app.db.errors import translate_db_error
from app.errors.base import AppError
from app.errors.common import (
    AccessDeniedError,
    AuthenticationRequiredError,
    DatabaseBusyError,
    DatabaseUnavailableError,
    InternalServerError,
    InvalidRequestError,
    MalformedBodyError,
    MethodNotAllowedError,
    RouteNotFoundError,
    UnexpectedHttpError,
)
from app.errors.schemas import ProblemDetail
from app.errors.validation import JSON_INVALID_TYPE, to_field_errors

logger = logging.getLogger(__name__)

CODE_SEPARATOR: Final = "_"
SLUG_SEPARATOR: Final = "-"
TYPE_PATH_SEPARATOR: Final = "/"


def language_of(request: Request) -> Language:
    settings: Settings = request.app.state.settings
    return negotiate_language(
        request.headers.get(ACCEPT_LANGUAGE_HEADER), settings.default_language
    )


def trace_id_of(request: Request) -> str:
    trace_id = getattr(request.state, TRACE_ID_STATE_KEY, None)
    return str(trace_id) if trace_id else uuid.uuid4().hex


def problem_response(
    request: Request, error: AppError, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    settings: Settings = request.app.state.settings
    language = language_of(request)
    trace_id = trace_id_of(request)
    status = error.status_code
    slug = error.code.lower().replace(CODE_SEPARATOR, SLUG_SEPARATOR)
    body = ProblemDetail(
        type=f"{settings.error_type_base_url}{TYPE_PATH_SEPARATOR}{slug}",
        title=status.phrase,
        status=status.value,
        detail=error.render(language),
        code=error.code,
        instance=request.url.path,
        trace_id=trace_id,
        errors=list(error.details) or None,
    )
    if status >= HTTPStatus.INTERNAL_SERVER_ERROR:
        logger.error("%s trace_id=%s path=%s", error.code, trace_id, request.url.path)
    return JSONResponse(
        body.model_dump(exclude_none=True),
        status_code=status.value,
        media_type=PROBLEM_JSON_MEDIA_TYPE,
        headers={
            **(headers or {}),
            REQUEST_ID_HEADER: trace_id,
            CONTENT_LANGUAGE_HEADER: language.value,
        },
    )


async def handle_app_error(request: Request, exc: Exception) -> JSONResponse:
    error = exc if isinstance(exc, AppError) else InternalServerError()
    return problem_response(request, error)


async def handle_request_validation(request: Request, exc: Exception) -> JSONResponse:
    errors = exc.errors() if isinstance(exc, RequestValidationError) else []
    if any(error.get("type") == JSON_INVALID_TYPE for error in errors):
        return problem_response(request, MalformedBodyError())
    details = to_field_errors(errors, language_of(request))
    return problem_response(request, InvalidRequestError(details))


def _http_error(request: Request, status: HTTPStatus) -> AppError:
    path = request.url.path
    match status:
        case HTTPStatus.NOT_FOUND:
            return RouteNotFoundError(path=path)
        case HTTPStatus.METHOD_NOT_ALLOWED:
            return MethodNotAllowedError(method=request.method, path=path)
        case HTTPStatus.UNAUTHORIZED:
            return AuthenticationRequiredError()
        case HTTPStatus.FORBIDDEN:
            return AccessDeniedError()
        case _:
            return UnexpectedHttpError(status)


async def handle_http_exception(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):
        return problem_response(request, InternalServerError())
    error = _http_error(request, HTTPStatus(exc.status_code))
    return problem_response(request, error, headers=exc.headers)


async def handle_database_error(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, DBAPIError):
        return problem_response(request, InternalServerError())
    logger.warning("database error trace_id=%s: %s", trace_id_of(request), exc.orig)
    return problem_response(request, translate_db_error(exc))


async def handle_pool_timeout(request: Request, _exc: Exception) -> JSONResponse:
    return problem_response(request, DatabaseBusyError())


async def handle_connection_error(request: Request, exc: Exception) -> JSONResponse:
    logger.warning("database connection failed trace_id=%s: %s", trace_id_of(request), exc)
    return problem_response(request, DatabaseUnavailableError())


async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "unhandled %s trace_id=%s path=%s",
        type(exc).__name__,
        trace_id_of(request),
        request.url.path,
        exc_info=exc,
    )
    return problem_response(request, InternalServerError())


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(RequestValidationError, handle_request_validation)
    app.add_exception_handler(StarletteHTTPException, handle_http_exception)
    app.add_exception_handler(DBAPIError, handle_database_error)
    app.add_exception_handler(PoolTimeoutError, handle_pool_timeout)
    app.add_exception_handler(ConnectionError, handle_connection_error)
    app.add_exception_handler(Exception, handle_unexpected)
