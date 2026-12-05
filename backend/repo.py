from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator, Optional

from sqlalchemy.orm import Session

from .db import Activity, Score, SessionLocal, User


@contextmanager
def get_session() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_or_create_user(name: str, age: Optional[int] = None, sex: Optional[str] = None) -> User:
    # Ensure migration runs first
    try:
        from backend.db import _run_migration, get_engine
        _run_migration(get_engine())
    except Exception:
        pass  # Migration will retry
    
    with get_session() as s:
        try:
            user = s.query(User).filter(User.name == name).first()
        except Exception as e:
            # If query fails due to missing columns, run migration and retry
            try:
                from backend.db import _run_migration, get_engine
                _run_migration(get_engine())
                user = s.query(User).filter(User.name == name).first()
            except Exception:
                # If still fails, create new user
                user = None
        
        if user is None:
            user = User(name=name, age=age, sex=sex)
            s.add(user)
            s.flush()
        else:
            # Update if provided
            if age is not None:
                user.age = age
            if sex is not None:
                user.sex = sex
            s.add(user)
        return user


def record_activity(user_id: int, kind: str, name: str) -> Activity:
    with get_session() as s:
        activity = Activity(user_id=user_id, kind=kind, name=name)
        s.add(activity)
        s.flush()
        return activity


def complete_activity(activity_id: int) -> None:
    from datetime import datetime

    with get_session() as s:
        activity = s.query(Activity).get(activity_id)
        if activity:
            activity.completed_at = datetime.utcnow()
            s.add(activity)


def add_score(user_id: int, activity_name: str, metric: str, value: int) -> Score:
    with get_session() as s:
        score = Score(user_id=user_id, activity_name=activity_name, metric=metric, value=value)
        s.add(score)
        s.flush()
        return score


def get_user_scores(user_id: int) -> list[Score]:
    with get_session() as s:
        return list(s.query(Score).filter(Score.user_id == user_id).order_by(Score.recorded_at.desc()).all())




