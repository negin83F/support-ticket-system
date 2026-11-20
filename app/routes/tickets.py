"""Ticket CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Ticket
from app.schemas import TicketCreate, TicketRead, TicketStatusUpdate

router = APIRouter(prefix="/tickets", tags=["tickets"])


def get_ticket_or_404(ticket_id: int, db: Session) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.post("", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)) -> Ticket:
    ticket = Ticket(**payload.model_dump())
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("", response_model=list[TicketRead])
def list_tickets(db: Session = Depends(get_db)) -> list[Ticket]:
    return list(db.scalars(select(Ticket).order_by(Ticket.id)))


@router.get("/{ticket_id}", response_model=TicketRead)
def retrieve_ticket(
    ticket_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> Ticket:
    return get_ticket_or_404(ticket_id, db)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
def update_ticket_status(
    payload: TicketStatusUpdate,
    ticket_id: int = Path(gt=0),
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = get_ticket_or_404(ticket_id, db)
    ticket.status = payload.status
    db.commit()
    db.refresh(ticket)
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int = Path(gt=0), db: Session = Depends(get_db)
) -> None:
    ticket = get_ticket_or_404(ticket_id, db)
    db.delete(ticket)
    db.commit()
