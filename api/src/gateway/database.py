from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from gateway.settings import settings

engine = create_async_engine(f"sqlite+aiosqlite:///{settings.DATABASE_PATH}", echo=settings.is_development)

async_session_factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=True)
