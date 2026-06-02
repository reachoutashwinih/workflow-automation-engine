# workflows/ticket_workflow.py

from app.services.classifier import classify_issue
from app.services.priority_engine import determine_priority
from app.services.routing_engine import assign_team
from app.storage.state_store import update_ticket_state
import time

def safe_execute(func, retries=3, delay=1):

    last_error = None

    for attempt in range(1, retries + 1):
        try:
            return func()

        except Exception as e:
            last_error = str(e)
            time.sleep(delay)

    raise Exception(f"Workflow failed after {retries} retries. Last error: {last_error}")

def process_ticket(ticket):

    processing_log = []

    def workflow():

        update_ticket_state(ticket.ticket_id, {"state": "RECEIVED"})
        processing_log.append("RECEIVED")

        category = classify_issue(ticket.message)
        update_ticket_state(ticket.ticket_id, {"state": "CLASSIFIED", "category": category})
        processing_log.append("CLASSIFIED")

        priority = determine_priority(category)
        update_ticket_state(ticket.ticket_id, {"state": "PRIORITIZED", "priority": priority})
        processing_log.append("PRIORITIZED")

        team = assign_team(category)
        update_ticket_state(ticket.ticket_id, {"state": "ROUTED", "team": team})
        processing_log.append("ROUTED")

        update_ticket_state(ticket.ticket_id, {"state": "COMPLETED"})
        processing_log.append("COMPLETED")

        return {
            "ticket_id": ticket.ticket_id,
            "category": category,
            "priority": priority,
            "assigned_team": team,
            "processing_log": processing_log
        }

    return safe_execute(workflow)