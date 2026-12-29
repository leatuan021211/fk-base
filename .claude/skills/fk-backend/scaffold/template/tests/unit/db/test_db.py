from unittest.mock import AsyncMock

import pytest
from sqlalchemy.exc import DBAPIError, IntegrityError, OperationalError

from app.db.errors import (
    ConstraintErrorRegistry,
    PgErrorCode,
    constraint_errors,
    translate_db_error,
)
from app.db.transaction import SqlAlchemyTransaction
from app.errors.base import AppError, ConflictError, translations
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


class DriverError(Exception):
    """Stands in for an asyncpg error: carries sqlstate, constraint name and detail."""

    def __init__(
        self, sqlstate: str | None = None, constraint_name: str | None = None, detail: str = ""
    ) -> None:
        super().__init__(sqlstate)
        self.sqlstate = sqlstate
        self.constraint_name = constraint_name
        self.detail = detail


class WrappedDriverError(Exception):
    """Stands in for SQLAlchemy's adapted error whose ``__cause__`` is the driver error."""


def db_error(cls: type[DBAPIError] = DBAPIError, **driver: str | None) -> DBAPIError:
    return cls("SELECT 1", {}, DriverError(**driver))  # type: ignore[arg-type]


class TestTranslateDbError:
    @pytest.mark.parametrize(
        ("sqlstate", "expected"),
        [
            (PgErrorCode.UNIQUE_VIOLATION, DuplicateValueError),
            (PgErrorCode.NOT_NULL_VIOLATION, RequiredValueMissingError),
            (PgErrorCode.CHECK_VIOLATION, ConstraintViolationError),
            (PgErrorCode.STRING_TOO_LONG, ValueTooLongError),
            (PgErrorCode.NUMERIC_OUT_OF_RANGE, ValueOutOfRangeError),
            (PgErrorCode.CHARACTER_NOT_STORABLE, TextNotStorableError),
            (PgErrorCode.SERIALIZATION_FAILURE, ConcurrentUpdateError),
            (PgErrorCode.DEADLOCK_DETECTED, ConcurrentUpdateError),
            (PgErrorCode.QUERY_CANCELED, DatabaseTimeoutError),
            ("08006", DatabaseUnavailableError),
            ("XX000", DatabaseError),
        ],
    )
    def test_should_map_sqlstate_to_error_when_no_constraint_is_registered(
        self, sqlstate: str, expected: type[AppError]
    ) -> None:
        assert type(translate_db_error(db_error(sqlstate=sqlstate))) is expected

    @pytest.mark.parametrize(
        ("detail", "expected"),
        [
            ('Key (id)=(1) is still referenced from table "x".', ResourceInUseError),
            ('Key (owner_id)=(9) is not present in table "y".', ReferenceNotFoundError),
        ],
    )
    def test_should_tell_in_use_from_missing_reference_when_foreign_key_fails(
        self, detail: str, expected: type[AppError]
    ) -> None:
        error = db_error(sqlstate=PgErrorCode.FOREIGN_KEY_VIOLATION, detail=detail)
        assert type(translate_db_error(error)) is expected

    def test_should_use_feature_error_when_constraint_is_registered(self) -> None:
        class GadgetNameTakenError(ConflictError):
            code = "TEST_GADGET_NAME_TAKEN"
            messages = translations(en="taken", vi="đã dùng")

        constraint_errors.register("uq_test_gadgets_name", GadgetNameTakenError)
        error = db_error(
            sqlstate=PgErrorCode.UNIQUE_VIOLATION, constraint_name="uq_test_gadgets_name"
        )
        assert isinstance(translate_db_error(error), GadgetNameTakenError)

    def test_should_read_driver_error_when_it_is_the_cause(self) -> None:
        wrapped = WrappedDriverError()
        wrapped.__cause__ = DriverError(sqlstate=PgErrorCode.UNIQUE_VIOLATION)
        error = DBAPIError("SELECT 1", {}, wrapped)  # type: ignore[arg-type]
        assert isinstance(translate_db_error(error), DuplicateValueError)

    def test_should_report_unavailable_when_error_is_operational(self) -> None:
        assert isinstance(translate_db_error(db_error(OperationalError)), DatabaseUnavailableError)


class TestConstraintErrorRegistry:
    def test_should_reject_mapping_when_constraint_is_already_mapped(self) -> None:
        registry = ConstraintErrorRegistry()
        registry.register("uq_a", DuplicateValueError)
        registry.register("uq_a", DuplicateValueError)
        with pytest.raises(ValueError, match="already mapped"):
            registry.register("uq_a", ResourceInUseError)

    @pytest.mark.parametrize("name", [None, "", "unknown"])
    def test_should_return_none_when_constraint_is_unknown(self, name: str | None) -> None:
        assert ConstraintErrorRegistry().lookup(name) is None


@pytest.fixture
def db_session() -> AsyncMock:
    return AsyncMock()


class TestSqlAlchemyTransaction:
    async def test_should_commit_when_session_accepts(self, db_session: AsyncMock) -> None:
        await SqlAlchemyTransaction(db_session).commit()
        db_session.commit.assert_awaited_once()
        db_session.rollback.assert_not_awaited()

    async def test_should_rollback_and_translate_when_commit_fails(
        self, db_session: AsyncMock
    ) -> None:
        db_session.commit.side_effect = db_error(
            IntegrityError, sqlstate=PgErrorCode.UNIQUE_VIOLATION
        )
        with pytest.raises(DuplicateValueError):
            await SqlAlchemyTransaction(db_session).commit()
        db_session.rollback.assert_awaited_once()

    async def test_should_rollback_when_asked(self, db_session: AsyncMock) -> None:
        await SqlAlchemyTransaction(db_session).rollback()
        db_session.rollback.assert_awaited_once()
