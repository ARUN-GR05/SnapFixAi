from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from config import config


def normalize_database_url(url: str) -> str:
    """Use the installed psycopg v3 driver when a standard Postgres URI is provided."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url.removeprefix("postgres://")
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url.removeprefix("postgresql://")
    return url


def engine_kwargs(url: str) -> dict:
    """Return dialect-appropriate SQLAlchemy engine options for SQLite or Postgres poolers."""
    if url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    return {
        "pool_pre_ping": True,
        "pool_recycle": 300,
        # Disable server-side prepared statements so PgBouncer transaction pooling works cleanly.
        "connect_args": {"prepare_threshold": None},
    }


DATABASE_URL = normalize_database_url(config.DATABASE_URL)
engine = create_engine(DATABASE_URL, **engine_kwargs(DATABASE_URL))
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    with SessionLocal() as session:
        yield session
