import os
from collections.abc import AsyncGenerator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine

from gateway.settings import settings

TEST_DATABASE_PATH = settings.DATABASE_PATH.with_stem(f"{settings.DATABASE_PATH.stem}_test")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--persist", action="store_true", default=False, help="Persist test database after tests")


@pytest.fixture(scope="session")
async def test_async_engine(request: pytest.FixtureRequest) -> AsyncGenerator[AsyncEngine, None]:
    persist = bool(request.config.getoption("--persist"))

    if TEST_DATABASE_PATH.exists():
        os.remove(TEST_DATABASE_PATH)

    TEST_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    test_engine = create_async_engine(f"sqlite+aiosqlite:///{TEST_DATABASE_PATH}")

    alembic_config = Config("alembic.ini")
    alembic_config.attributes["configure_logger"] = False
    alembic_config.set_main_option("sqlalchemy.url", f"sqlite:///{TEST_DATABASE_PATH}")

    async with test_engine.begin() as conn:

        def run_upgrade(connection: Connection, cfg: Config) -> None:
            cfg.attributes["connection"] = connection
            command.upgrade(cfg, "head")

        await conn.run_sync(run_upgrade, alembic_config)

    yield test_engine

    await test_engine.dispose()
    if not persist and TEST_DATABASE_PATH.exists():
        os.remove(TEST_DATABASE_PATH)


@pytest.fixture(scope="function")
async def test_session(test_async_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    async with test_async_engine.begin() as connection:
        async with AsyncSession(connection, expire_on_commit=False, autoflush=False) as session:
            yield session
            await session.rollback()
