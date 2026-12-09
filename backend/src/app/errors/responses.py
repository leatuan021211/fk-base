"""OpenAPI ``responses=`` for routes: lists every error code a route can return."""

from collections import defaultdict
from typing import Any, Final

from app.errors.base import AppError
from app.errors.common import DatabaseUnavailableError, InternalServerError, InvalidRequestError
from app.errors.schemas import ProblemDetail

COMMON_ERRORS: Final[tuple[type[AppError], ...]] = (
    InvalidRequestError,
    DatabaseUnavailableError,
    InternalServerError,
)
CODE_LIST_SEPARATOR: Final = ", "


def error_responses(*errors: type[AppError]) -> dict[int | str, dict[str, Any]]:
    codes_by_status: dict[int, set[str]] = defaultdict(set)
    for error in (*errors, *COMMON_ERRORS):
        codes_by_status[error.status.value].add(error.code)
    return {
        status: {"model": ProblemDetail, "description": CODE_LIST_SEPARATOR.join(sorted(codes))}
        for status, codes in sorted(codes_by_status.items())
    }
