from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db.session import get_db
from app.db.models import Knowledge, Ticket
from app.api.users import get_current_user

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

CLOSED_STATUSES = {"resolved", "closed"}


class KnowledgeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    ticket_id: Optional[int] = None
    tags: Optional[str] = None 


class KnowledgeRead(BaseModel):
    id: int
    title: str
    content: str
    ticket_id: Optional[int]
    tags: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("", response_model=KnowledgeRead, status_code=201)
def create_knowledge(payload: KnowledgeCreate, db: Session = Depends(get_db)):
    if payload.ticket_id is not None:
        ticket = db.get(Ticket, payload.ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="ticket not found")

        if ticket.status not in CLOSED_STATUSES:
            raise HTTPException(status_code=400, detail="ticket must be resolved/closed to create knowledge")

    item = Knowledge(
        title=payload.title,
        content=payload.content,
        ticket_id=payload.ticket_id,
        tags=payload.tags,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("", response_model=list[KnowledgeRead])
def search_knowledge(
    query: Optional[str] = Query(default=None, description="Search in title/content/tags"),
    ticket_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Knowledge)
    if ticket_id is not None:
        q = q.filter(Knowledge.ticket_id == ticket_id)

    if query:
        like = f"%{query}%"
        q = q.filter(
            or_(
                Knowledge.title.ilike(like),
                Knowledge.content.ilike(like),
                Knowledge.tags.ilike(like),
            )
        )

    return q.order_by(Knowledge.id.desc()).all()
