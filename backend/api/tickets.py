from datetime import timezone
from typing import Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from auth.security import current_user
from database.db import get_db
from database.models import Ticket, User
from mcp_server.client import call_tool

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


class TicketIn(BaseModel):
    summary: str = Field(min_length=3, max_length=500)
    urgency: Literal["Low", "Medium", "Critical"]


@router.post("", status_code=201)
async def create(body: TicketIn, user: User = Depends(current_user)):
    return await call_tool("create_service_ticket", {"user_id": user.id, **body.model_dump()})


@router.get("")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Ticket).filter_by(user_id=user.id).order_by(Ticket.id.desc()).all()
    return [
        {
            "id": t.id,
            "summary": t.summary,
            "urgency": t.urgency,
            "created_at": (
                t.created_at.replace(tzinfo=timezone.utc) if t.created_at.tzinfo is None else t.created_at
            ).isoformat(),
        }
        for t in rows
    ]
