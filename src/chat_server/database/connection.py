"""Database connection and session management."""

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from chat_server.config import settings
from chat_server.logger import logger

engine: AsyncEngine | None = None
SessionLocal: sessionmaker | None = None


async def init_db() -> None:
    """Initialize database engine and create tables."""
    global engine, SessionLocal
    
    logger.info("Initializing database", url=settings.database_url)
    
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        future=True,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
    )
    
    SessionLocal = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    from chat_server.database.models import Base
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database initialized successfully")


async def close_db() -> None:
    """Close database connection pool."""
    global engine
    
    if engine:
        logger.info("Closing database connection")
        await engine.dispose()
        engine = None


async def get_session() -> AsyncSession:
    """Get an async database session."""
    if SessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")
    
    async with SessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error("Database session error", error=str(e))
            await session.rollback()
            raise
        finally:
            await session.close()
