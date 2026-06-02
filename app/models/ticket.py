# models/ticket.py

from pydantic import BaseModel

class Ticket(BaseModel):
    ticket_id: int
    customer: str
    message: str