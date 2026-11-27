"""Database connection and session management."""

import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from .models import Base, TABLE_DESCRIPTIONS, TableDoc
from utils.config import settings
from utils.logger import logger


engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
)

async_session_maker = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    os.makedirs("data", exist_ok=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        for name, desc in TABLE_DESCRIPTIONS.items():
            row = await session.get(TableDoc, name)
            if row is None:
                session.add(TableDoc(table_name=name, description=desc))
            else:
                row.description = desc
        await session.commit()

    logger.info("Database initialized successfully")


async def close_db():
    await engine.dispose()
    logger.info("Database connection closed")
