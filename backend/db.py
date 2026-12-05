from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


def _get_db_url() -> str:
    # Store database in project directory
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_dir = os.environ.get("PIYUUU_DB_DIR", project_dir)
    os.makedirs(db_dir, exist_ok=True)
    db_path = os.path.join(db_dir, "piyuuu.sqlite3")
    return f"sqlite:///{db_path}"


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=False, nullable=False)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sex: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    activities: Mapped[list[Activity]] = relationship("Activity", back_populates="user")
    scores: Mapped[list[Score]] = relationship("Score", back_populates="user")


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    kind: Mapped[str] = mapped_column(String(64))  # e.g., detection/therapy/game
    name: Mapped[str] = mapped_column(String(128))
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    user: Mapped[User] = relationship("User", back_populates="activities")


class Score(Base):
    __tablename__ = "scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    activity_name: Mapped[str] = mapped_column(String(128))
    metric: Mapped[str] = mapped_column(String(64))  # e.g., accuracy, wpm, completion_time
    value: Mapped[int] = mapped_column(Integer)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped[User] = relationship("User", back_populates="scores")


def get_engine(echo: bool = False):
    return create_engine(_get_db_url(), echo=echo, future=True)


def _run_migration(engine):
    """Add age and sex columns to users table if they don't exist."""
    from sqlalchemy import text
    
    try:
        # First, check if users table exists
        with engine.connect() as check_conn:
            result = check_conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
            ))
            table_exists = result.fetchone() is not None
        
        if not table_exists:
            # Table doesn't exist yet, will be created by create_all
            return
        
        # Table exists, check and add columns
        with engine.begin() as conn:
            # Check if age column exists
            try:
                result = conn.execute(text(
                    "SELECT COUNT(*) FROM pragma_table_info('users') WHERE name='age'"
                ))
                age_exists = result.scalar() > 0
            except Exception:
                age_exists = False
            
            # Check if sex column exists
            try:
                result = conn.execute(text(
                    "SELECT COUNT(*) FROM pragma_table_info('users') WHERE name='sex'"
                ))
                sex_exists = result.scalar() > 0
            except Exception:
                sex_exists = False
            
            # Add age column if missing
            if not age_exists:
                try:
                    conn.execute(text("ALTER TABLE users ADD COLUMN age INTEGER"))
                except Exception:
                    pass  # Column might already exist
            
            # Add sex column if missing
            if not sex_exists:
                try:
                    conn.execute(text("ALTER TABLE users ADD COLUMN sex VARCHAR(20)"))
                except Exception:
                    pass  # Column might already exist
    except Exception:
        pass  # Migration failed, will retry on next call


def create_session_factory(echo: bool = False):
    engine = get_engine(echo=echo)
    
    # Run migration BEFORE creating tables (in case table exists with old schema)
    _run_migration(engine)
    
    # Create tables if they don't exist
    Base.metadata.create_all(engine)
    
    # Run migration again after creating tables (in case table was just created)
    _run_migration(engine)
    
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


# Global Session factory for app usage
SessionLocal = create_session_factory(echo=False)




