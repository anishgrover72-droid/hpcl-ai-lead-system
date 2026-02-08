# app/db/session.py
# ==========================================================
# Database session management. Uses SQLite for dev/small-scale;
# swap engine for PostgreSQL in production.
# ==========================================================

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from app.db.models import Base

# Configurable; use env var for production overrides
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hpcl_lead_intel.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=os.getenv("SQL_ECHO", "false").lower() == "true",
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Create all tables. Call on app startup."""
    Base.metadata.create_all(bind=engine)


@contextmanager
def get_db():
    """Context manager for database sessions. Ensures rollback on error."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
