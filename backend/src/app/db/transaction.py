"""Transaction boundary used by services. Services depend on the Protocol only."""

from typing import Protocol

from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.errors import translate_db_error


class Transaction(Protocol):
    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...


class SqlAlchemyTransaction:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def commit(self) -> None:
        try:
            await self._session.commit()
        except DBAPIError as exc:
            await self._session.rollback()
            raise translate_db_error(exc) from exc

    async def rollback(self) -> None:
        await self._session.rollback()
