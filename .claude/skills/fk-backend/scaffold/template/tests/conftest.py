"""Shared fixtures.

* Unit tests use none of the database fixtures and run without PostgreSQL.
* Any test that uses ``migrated_database`` (directly or via ``app``/``client``/``session``)
  is marked ``integration`` automatically. Run only fast tests: ``pytest -m "not integration"``.
* The database is TEST_DATABASE_URL, or a throw-away PostgreSQL container
  (testcontainers). Migrations run up once per session and down at the end, so every
  migration's downgrade is exercised too. Rows are truncated after every test.
"""

import os
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import Final

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.core.config import Environment, Settings
from app.db.models import Base
from app.main import create_app

PROJECT_ROOT: Final = Path(__file__).resolve().parent.parent
TEST_DATABASE_URL_ENV: Final = "TEST_DATABASE_URL"
POSTGRES_IMAGE: Final = "postgres:17"
ASYNC_DRIVER: Final = "asyncpg"
BASE_URL: Final = "http://testserver"
HEAD_REVISION: Final = "head"
BASE_REVISION: Final = "base"
INTEGRATION_FIXTURE: Final = "migrated_database"


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if INTEGRATION_FIXTURE in getattr(item, "fixturenames", ()):
            item.add_marker(pytest.mark.integration)


@pytest.fixture(scope="session")
def database_url() -> Iterator[str]:
    configured = os.environ.get(TEST_DATABASE_URL_ENV)
    if configured:
        yield configured
        return
    from testcontainers.community.postgres import PostgresContainer  # noqa: PLC0415  # only when needed

    with PostgresContainer(POSTGRES_IMAGE, driver=ASYNC_DRIVER) as container:
        yield container.get_connection_url()


@pytest.fixture(scope="session")
def migrated_database(database_url: str) -> Iterator[str]:
    config = Config(str(PROJECT_ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    command.upgrade(config, HEAD_REVISION)
    yield database_url
    command.downgrade(config, BASE_REVISION)


async def truncate_all_tables(database_url: str) -> None:
    tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
    if not tables:
        return
    engine = create_async_engine(database_url)
    async with engine.begin() as connection:
        await connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    await engine.dispose()


@pytest.fixture
def settings(migrated_database: str) -> Settings:
    return Settings(database_url=migrated_database, environment=Environment.TEST)


@pytest.fixture
async def app(settings: Settings) -> AsyncIterator[FastAPI]:
    application = create_app(settings)
    async with application.router.lifespan_context(application):
        yield application
    await truncate_all_tables(settings.database_url)


@pytest.fixture
async def client(app: FastAPI) -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url=BASE_URL) as http_client:
        yield http_client


@pytest.fixture
async def session(app: FastAPI) -> AsyncIterator[AsyncSession]:
    async with app.state.session_factory() as db_session:
        yield db_session
