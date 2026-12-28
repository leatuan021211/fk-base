"""Translate database driver errors into AppErrors, so services never see SQL errors.

Features map their own constraint names to precise errors::

    constraint_errors.register(NAME_UNIQUE_CONSTRAINT, ProductNameTakenError)
"""

from collections.abc import Callable
from enum import StrEnum
from typing import Final

from sqlalchemy.exc import DBAPIError, InterfaceError, OperationalError

from app.errors.base import AppError
from app.errors.common import (
    ConcurrentUpdateError,
    ConstraintViolationError,
    DatabaseError,
    DatabaseTimeoutError,
    DatabaseUnavailableError,
    DuplicateValueError,
    ReferenceNotFoundError,
    RequiredValueMissingError,
    ResourceInUseError,
    TextNotStorableError,
    ValueOutOfRangeError,
    ValueTooLongError,
)


class PgErrorCode(StrEnum):
    """PostgreSQL SQLSTATE codes the API distinguishes."""

    UNIQUE_VIOLATION = "23505"
    FOREIGN_KEY_VIOLATION = "23503"
    NOT_NULL_VIOLATION = "23502"
    CHECK_VIOLATION = "23514"
    STRING_TOO_LONG = "22001"
    NUMERIC_OUT_OF_RANGE = "22003"
    CHARACTER_NOT_STORABLE = "22021"
    SERIALIZATION_FAILURE = "40001"
    DEADLOCK_DETECTED = "40P01"
    QUERY_CANCELED = "57014"


CONNECTION_ERROR_CLASS: Final = "08"
STILL_REFERENCED_MARKER: Final = "is still referenced"

type ErrorFactory = Callable[[], AppError]

_BY_SQLSTATE: Final[dict[str, ErrorFactory]] = {
    PgErrorCode.UNIQUE_VIOLATION: DuplicateValueError,
    PgErrorCode.NOT_NULL_VIOLATION: RequiredValueMissingError,
    PgErrorCode.CHECK_VIOLATION: ConstraintViolationError,
    PgErrorCode.STRING_TOO_LONG: ValueTooLongError,
    PgErrorCode.NUMERIC_OUT_OF_RANGE: ValueOutOfRangeError,
    PgErrorCode.CHARACTER_NOT_STORABLE: TextNotStorableError,
    PgErrorCode.SERIALIZATION_FAILURE: ConcurrentUpdateError,
    PgErrorCode.DEADLOCK_DETECTED: ConcurrentUpdateError,
    PgErrorCode.QUERY_CANCELED: DatabaseTimeoutError,
}


class ConstraintErrorRegistry:
    """Maps a constraint name to the feature error it means."""

    def __init__(self) -> None:
        self._factories: dict[str, ErrorFactory] = {}

    def register(self, constraint: str, factory: ErrorFactory) -> None:
        if self._factories.get(constraint, factory) is not factory:
            message = f"constraint {constraint} is already mapped"
            raise ValueError(message)
        self._factories[constraint] = factory

    def lookup(self, constraint: str | None) -> ErrorFactory | None:
        return self._factories.get(constraint) if constraint else None


constraint_errors: Final = ConstraintErrorRegistry()


def _driver_attribute(exc: DBAPIError, name: str) -> str | None:
    """Read an attribute from the DBAPI error or the asyncpg error it wraps."""
    for source in (exc.orig, getattr(exc.orig, "__cause__", None)):
        value = getattr(source, name, None)
        if value is not None:
            return str(value)
    return None


def translate_db_error(exc: DBAPIError) -> AppError:
    factory = constraint_errors.lookup(_driver_attribute(exc, "constraint_name"))
    if factory is not None:
        return factory()
    sqlstate = _driver_attribute(exc, "sqlstate") or _driver_attribute(exc, "pgcode") or ""
    if sqlstate == PgErrorCode.FOREIGN_KEY_VIOLATION:
        detail = _driver_attribute(exc, "detail") or ""
        return (
            ResourceInUseError() if STILL_REFERENCED_MARKER in detail else ReferenceNotFoundError()
        )
    if sqlstate in _BY_SQLSTATE:
        return _BY_SQLSTATE[sqlstate]()
    if sqlstate.startswith(CONNECTION_ERROR_CLASS) or isinstance(
        exc, (OperationalError, InterfaceError)
    ):
        return DatabaseUnavailableError()
    return DatabaseError()
