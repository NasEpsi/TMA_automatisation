from datetime import datetime
from typing import Optional
from app.db.models import Ticket, User, WorkLog
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from datetime import timedelta 
from app.services.sla import get_target_hours, compute_due_at
from app.db.models import Ticket, User, WorkLog, SLAConfig  
from app.db.session import get_db
from app.api.users import get_current_user


router = APIRouter(prefix="/tickets", tags=["tickets"])

ALLOWED_TYPES = {"bug", "feature"}
ALLOWED_PRIORITIES = {"P1", "P2", "P3", "P4"}
ALLOWED_STATUSES = {"open", "in_progress", "resolved", "closed"}


class TicketCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    type: str
    priority: str
    description: Optional[str] = None



class TicketUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    type: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None
    assignee_id: Optional[int] = None



class TicketRead(BaseModel):
    id: int
    title: str
    type: str
    priority: str
    status: str
    description: Optional[str]
    requester_id: int
    created_at: datetime
    updated_at: datetime
    assignee_id: Optional[int]
    due_at: Optional[datetime]

    
class WorkLogCreate(BaseModel):
    user_id: int
    spent_minutes: int = Field(gt=0, le=24 * 60)
    comment: Optional[str] = None

class WorkLogRead(BaseModel):
    id: int
    ticket_id: int
    user_id: int
    spent_minutes: int
    comment: Optional[str]
    logged_at: datetime

    class Config:
        from_attributes = True


def _validate_values(ticket_type: str | None, priority: str | None, status: str | None):
    if ticket_type is not None and ticket_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=422, detail="type must be 'bug' or 'feature'")
    if priority is not None and priority not in ALLOWED_PRIORITIES:
        raise HTTPException(status_code=422, detail="priority must be P1, P2, P3 or P4")
    if status is not None and status not in ALLOWED_STATUSES:
        raise HTTPException(status_code=422, detail="status must be open, in_progress, resolved or closed")


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    _validate_values(payload.type, payload.priority, "open")

    now = datetime.utcnow()
    try:
        target_hours = get_target_hours(db, payload.priority)
    except ValueError:
        raise HTTPException(status_code=400, detail="SLAConfig missing for this priority")

    due_at = compute_due_at(now, target_hours)

    ticket = Ticket(
        title=payload.title,
        type=payload.type,
        priority=payload.priority,
        status="open",
        description=payload.description,
        requester_id=user.id,
        due_at=due_at,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("", response_model=list[TicketRead])
def list_tickets(
    status: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    assignee_id: Optional[int] = Query(default=None),
    text: Optional[str] = Query(
        default=None,
        description="Recherche dans le titre et la description",
    ),
    requester_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Validation basique des valeurs fournies
    _validate_values(ticket_type=None, priority=priority, status=status)
 
    q = db.query(Ticket)
 
    # Visibilité : un client ne voit que ses propres tickets
    if user.role == "client":
        q = q.filter(Ticket.requester_id == user.id)
    else:
        if requester_id is not None:
            q = q.filter(Ticket.requester_id == requester_id)
 
    # Filtres simples
    if status is not None:
        q = q.filter(Ticket.status == status)
 
    if priority is not None:
        q = q.filter(Ticket.priority == priority)
 
    if assignee_id is not None:
        q = q.filter(Ticket.assignee_id == assignee_id)
 
    # Recherche texte (titre + description)
    if text:
        like = f"%{text}%"
        q = q.filter(
            or_(
                Ticket.title.ilike(like),
                Ticket.description.ilike(like),
            )
        )
 
    return q.order_by(Ticket.id.desc()).all()


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")

    if user.role == "client" and ticket.requester_id != user.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return ticket


@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")
    update_data = payload.model_dump(exclude_unset=True)

    if user.role == "client":
        forbidden_fields = {"priority", "status", "assignee_id"}
        is_trying_forbidden_update = any(field in update_data for field in forbidden_fields)
        if is_trying_forbidden_update:
            raise HTTPException(status_code=403, detail="Forbidden")

        if ticket.requester_id != user.id:
            raise HTTPException(status_code=403, detail="Forbidden")

    _validate_values(
        ticket_type=update_data.get("type"),
        priority=update_data.get("priority"),
        status=update_data.get("status"),
    )

    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        assignee = db.get(User, update_data["assignee_id"])
        if not assignee:
            raise HTTPException(status_code=404, detail="assignee not found")

    if "priority" in update_data:
        new_priority = update_data.pop("priority")

        now = datetime.utcnow()
        try:
            target_hours = get_target_hours(db, new_priority)
        except ValueError:
            raise HTTPException(status_code=400, detail="SLAConfig missing for this priority")

        ticket.priority = new_priority
        ticket.due_at = compute_due_at(now, target_hours)

    for field_name, field_value in update_data.items():
        setattr(ticket, field_name, field_value)

    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")

    db.delete(ticket)
    db.commit()
    return None


@router.post("/{ticket_id}/worklogs", response_model=WorkLogRead, status_code=201)
def add_worklog(ticket_id: int,
        payload: WorkLogCreate,
        db: Session = Depends(get_db),
        user: User = Depends(get_current_user),
    ):
    if user.role not in {"agent", "admin"}:
        raise HTTPException(status_code=403, detail="Forbidden")

    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="ticket not found")

    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="user not found")

    wl = WorkLog(
        ticket_id=ticket_id,
        user_id=payload.user_id,
        spent_minutes=payload.spent_minutes,
        comment=payload.comment,
    )
    db.add(wl)

    ticket.updated_at = datetime.utcnow()
    db.add(ticket)

    db.commit()
    db.refresh(wl)
    return wl

