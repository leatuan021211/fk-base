"""Generic SQLAlchemy repository. Feature repositories subclass it and add queries."""

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Entity
from app.db.errors import translate_db_error


class SqlAlchemyRepository[EntityT: Entity]:
    model: type[EntityT]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, entity_id: uuid.UUID) -> EntityT | None:
        return await self._session.get(self.model, entity_id)

    async def list_page(self, offset: int, limit: int) -> Sequence[EntityT]:
        statement = (
            select(self.model)
            .order_by(self.model.created_at.desc(), self.model.id)
            .offset(offset)
            .limit(limit)
        )
        return (await self._session.scalars(statement)).all()

    async def count(self) -> int:
        total = await self._session.scalar(select(func.count()).select_from(self.model))
        return int(total or 0)

    async def add(self, entity: EntityT) -> EntityT:
        self._session.add(entity)
        await self._flush()
        await self._session.refresh(entity)
        return entity

    async def save(self, entity: EntityT) -> EntityT:
        await self._flush()
        await self._session.refresh(entity)
        return entity

    async def delete(self, entity: EntityT) -> None:
        await self._session.delete(entity)
        await self._flush()

    async def _flush(self) -> None:
        try:
            await self._session.flush()
        except DBAPIError as exc:
            raise translate_db_error(exc) from exc
