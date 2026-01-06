from datetime import datetime
from typing import Dict, Optional
 
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session
 
from app.db.models import Ticket, User
from app.db.session import get_db
from app.api.users import get_current_user
from app.services.sla_alerts import NON_RESOLVED
 
 
router = APIRouter(prefix="/reports", tags=["reports"])
 
 
class DashboardMetrics(BaseModel):
    mttr_hours: Optional[float]
    open_tickets_by_priority: Dict[str, int]
    sla_compliance_rate: Optional[float]
 
 
@router.get("/dashboard", response_model=DashboardMetrics)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # On limite ce tableau de bord aux rôles internes
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Forbidden")
 
    # MTTR (Mean Time To Resolve) : moyenne (closed_at - created_at) pour les tickets fermés
    resolved_tickets = (
        db.query(Ticket)
        .filter(Ticket.closed_at.isnot(None))
        .all()
    )
 
    if resolved_tickets:
        total_seconds = sum(
            (t.closed_at - t.created_at).total_seconds()
            for t in resolved_tickets
            if t.closed_at is not None
        )
        mttr_hours: Optional[float] = total_seconds / len(resolved_tickets) / 3600.0
    else:
        mttr_hours = None
 
    # Tickets ouverts par priorité (on considère "open" et "in_progress" comme ouverts)
    open_by_priority_rows = (
        db.query(Ticket.priority, func.count(Ticket.id))
        .filter(Ticket.status.in_(list(NON_RESOLVED)))
        .group_by(Ticket.priority)
        .all()
    )
    open_tickets_by_priority: Dict[str, int] = {
        priority: count for priority, count in open_by_priority_rows
    }
 
    # Taux de respect du SLA : tickets fermés avant la date d'échéance / total tickets fermés avec une due_at
    closed_with_sla = (
        db.query(Ticket)
        .filter(Ticket.closed_at.isnot(None))
        .filter(Ticket.due_at.isnot(None))
        .all()
    )
 
    if closed_with_sla:
        respected = sum(
            1
            for t in closed_with_sla
            if t.closed_at is not None and t.due_at is not None and t.closed_at <= t.due_at
        )
        sla_compliance_rate: Optional[float] = respected / len(closed_with_sla)
    else:
        sla_compliance_rate = None
 
    return DashboardMetrics(
        mttr_hours=mttr_hours,
        open_tickets_by_priority=open_tickets_by_priority,
        sla_compliance_rate=sla_compliance_rate,
    )