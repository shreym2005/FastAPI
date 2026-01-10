from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import AsyncGenerator
from app.core.settings import settings

# Create asynchronous database engine
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    future=True,
)

async def create_db_and_tables():
    """
    Create all database tables using SQLModel metadata.
    Runs during application startup to ensure required tables exist.
    """
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

# Session factory for async database interactions
async_session = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Provide an async database session.
    Used as a FastAPI dependency in endpoints.
    Ensures session is opened before request and closed afterward.
    """
    async with async_session() as session:
        yield session
