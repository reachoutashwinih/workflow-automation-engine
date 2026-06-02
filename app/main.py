from fastapi import FastAPI

from app.models.ticket import Ticket
from app.workflows.ticket_workflow import process_ticket

app = FastAPI()

@app.post("/process-ticket")
def process(ticket: Ticket):

    try:
        result = process_ticket(ticket)
        return {
            "status": "SUCCESS",
            "data": result
        }

    except Exception as e:
        return {
            "status": "FAILED",
            "error": str(e)
        }