'''
Sets up async database layer for the app, three responsibility
1. Base - Ties all tables into one metadata registry
2. Engine - process wide connection pool to pgsql, db calls don't block fastAPI's event loop
3. SessionLocal + get_session - factory for short-lived per-request session
'''
from __future__ import annotations
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker,create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

class Base(DeclarativeBase):
    '''
    declarative base all ORM models inherit from

    a single base ties every table to one metadata registry, 
    which Alembic introspects to autogenerate migrations

    TODO: Alembic script
    '''

_settings_ = get_settings()

engine = create_async_engine(
    _settings_.database_url,
    echo=False,
    pool_pre_ping=True
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_session()->AsyncGenerator[AsyncSession,None]:
    async with SessionLocal() as session:
        yield session