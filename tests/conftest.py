from collections.abc import AsyncGenerator

import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from infrastructure.persistence.sqlalchemy.database import (
    Base,
    create_engine,
    get_session_factory,
)


@pytest_asyncio.fixture
async def engine() -> AsyncGenerator[AsyncEngine]:
    _engine = create_engine()
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield _engine
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await _engine.dispose()


@pytest_asyncio.fixture
async def session(
    engine: AsyncEngine,
) -> AsyncGenerator[AsyncSession]:
    factory = get_session_factory(engine=engine)
    async with factory() as sess:
        yield sess
