from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.db.models import SLAConfig


def get_target_hours(db: Session, priority: str) -> int:
    config = db.get(SLAConfig, priority)
    if not config:
        raise ValueError(f"No SLAConfig for priority {priority}")
    return config.target_hours


def compute_due_at(now: datetime, target_hours: int) -> datetime:
    return now + timedelta(hours=target_hours)
