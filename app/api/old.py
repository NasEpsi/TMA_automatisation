from datetime import datetime, timedelta
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import Ticket, User
from app.api.users import get_current_user

router = APIRouter(prefix="/reports", tags=["reports"])

PRIORITIES = ["P1", "P2", "P3", "P4"]


@router.get("/dashboard")
def dashboard(
    days: int = 30,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Forbidden")

    if days <= 0 or days > 365:
        raise HTTPException(status_code=422, detail="days must be between 1 and 365")

    now = datetime.utcnow()
    since = now - timedelta(days=days)

    # 1) Tickets ouverts par priorité
    open_statuses = ["open", "in_progress"]
    open_by_priority_rows = (
        db.query(Ticket.priority, func.count(Ticket.id))
        .filter(Ticket.status.in_(open_statuses))
        .group_by(Ticket.priority)
        .all()
    )
    open_by_priority = {priority: count for priority, count in open_by_priority_rows}

    # 2) MTTR (minutes) sur tickets clos/résolus dans la période
    closed_statuses = ["resolved", "closed"]
    closed_tickets = (
        db.query(Ticket)
        .filter(Ticket.status.in_(closed_statuses))
        .filter(Ticket.closed_at.isnot(None))
        .filter(Ticket.created_at.isnot(None))
        .filter(Ticket.closed_at >= since)
        .all()
    )

    mttr_minutes = None
    if closed_tickets:
        total_minutes = 0
        for t in closed_tickets:
            delta = t.closed_at - t.created_at
            total_minutes += int(delta.total_seconds() // 60)
        mttr_minutes = total_minutes / len(closed_tickets)

    # 3) SLA compliance (dans la période)
    sla_rows = (
        db.query(Ticket)
        .filter(Ticket.status.in_(closed_statuses))
        .filter(Ticket.due_at.isnot(None))
        .filter(Ticket.closed_at.isnot(None))
        .filter(Ticket.closed_at >= since)
        .all()
    )

    sla_global_total = 0
    sla_global_met = 0

    per_priority = {p: {"total": 0, "met": 0, "breached": 0} for p in PRIORITIES}

    for t in sla_rows:
        sla_global_total += 1
        per_priority[t.priority]["total"] += 1

        if t.closed_at <= t.due_at:
            sla_global_met += 1
            per_priority[t.priority]["met"] += 1
        else:
            per_priority[t.priority]["breached"] += 1

    sla_global_rate = None
    if sla_global_total > 0:
        sla_global_rate = sla_global_met / sla_global_total

    return {
        "period_days": days,
        "since": since.isoformat(),
        "now": now.isoformat(),
        "open_by_priority": {p: open_by_priority.get(p, 0) for p in PRIORITIES},
        "mttr_minutes": mttr_minutes,
        "sla": {
            "total_closed_in_period": sla_global_total,
            "met": sla_global_met,
            "breached": sla_global_total - sla_global_met,
            "rate": sla_global_rate,
            "by_priority": {
                p: {
                    **per_priority[p],
                    "rate": (per_priority[p]["met"] / per_priority[p]["total"]) if per_priority[p]["total"] else None
                }
                for p in PRIORITIES
            },
        },
    }
