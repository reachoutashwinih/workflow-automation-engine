import json
import os
from datetime import datetime

FILE_PATH = "workflow_state.json"


def load_state():
    if not os.path.exists(FILE_PATH):
        return {}

    with open(FILE_PATH, "r") as f:
        return json.load(f)


def save_state(data):
    with open(FILE_PATH, "w") as f:
        json.dump(data, f, indent=4)


def update_ticket_state(ticket_id, state_data):

    db = load_state()

    if str(ticket_id) not in db:
        db[str(ticket_id)] = []

    state_data["timestamp"] = datetime.utcnow().isoformat()

    db[str(ticket_id)].append(state_data)

    save_state(db)