import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://sportsuser:sportspass@mysql:3306/sportsdb",
)

# pool_pre_ping keeps connections healthy across restarts
engine = create_engine(DATABASE_URL, pool_pre_ping=True, echo=False, future=True)

SessionLocal = sessionmaker(
    bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, future=True
)

Base = declarative_base()


def init_db() -> None:
    """Create tables if they do not exist."""
    # Late import to avoid circular dependencies
    from importlib import import_module
    # Import models to register metadata mappings
    import_module("models")  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_session():
    """Return a new SQLAlchemy session.

    Usage:
        with get_session() as session:
            ...
    """
    return SessionLocal()
