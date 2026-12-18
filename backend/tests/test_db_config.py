from app.core.config import Settings, normalize_database_url
from app.core.db import Base, SessionLocal, engine


def test_normalize_database_url_uses_psycopg() -> None:
    """Normalize postgresql:// and postgres:// URLs to postgresql+psycopg://."""
    assert (
        normalize_database_url("postgresql://u:p@localhost:5432/db")
        == "postgresql+psycopg://u:p@localhost:5432/db"
    )
    assert (
        normalize_database_url("postgres://u:p@localhost:5432/db")
        == "postgresql+psycopg://u:p@localhost:5432/db"
    )
    assert (
        normalize_database_url("postgresql+psycopg://u:p@localhost:5432/db")
        == "postgresql+psycopg://u:p@localhost:5432/db"
    )


def test_db_objects_initialize_without_live_connection() -> None:
    """Verify SQLAlchemy engine, SessionLocal, and Base initialize offline."""
    settings = Settings(_env_file=None)
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert engine.dialect.name == "postgresql"
    assert SessionLocal.kw["bind"] is engine
    assert len(Base.metadata.tables) == 0
