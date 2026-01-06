from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.models import Ticket
from app.services.notifications import notify_sla_soon

NON_RESOLVED = {"open", "in_progress"}
def check_sla_alerts(db: Session, now: datetime | None = None) -> int:
    if now is None:
        now = datetime.utcnow()

    threshold = now + timedelta(hours=4)

    tickets = (
        db.query(Ticket)
        .filter(Ticket.status.in_(list(NON_RESOLVED)))
        .filter(Ticket.due_at.isnot(None))
        .filter(Ticket.due_at <= threshold)
        .all()
    )

    for t in tickets:
        notify_sla_soon(t.id, t.priority, t.due_at.isoformat() if t.due_at else "")
    return len(tickets)
