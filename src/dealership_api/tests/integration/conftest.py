from collections.abc import AsyncIterator

import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession
)

from dealership_api.models import Base


TEST_DATABASE_URL = (
    "postgresql+asyncpg://dealership_test:"
    "test_password@127.0.0.1:5434/dealership_test"
)


@pytest_asyncio.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(TEST_DATABASE_URL)

    try:
        async with engine.begin() as connection:
            await connection.execute(
                text("CREATE EXTENSION IF NOT EXISTS vector")
            )

            await connection.run_sync(Base.metadata.create_all)

        async with engine.connect() as connection:
            transaction = await connection.begin()

            try:
                async with AsyncSession(
                    bind=connection,
                    expire_on_commit=False,
                    join_transaction_mode="create_savepoint"
                ) as session:

                    yield session

            finally:
                if transaction.is_active:
                    await transaction.rollback()

    finally:
        await engine.dispose()