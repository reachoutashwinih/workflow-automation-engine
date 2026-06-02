# services/routing_engine.py

def assign_team(category):

    routing = {
        "Account Access": "Support",
        "Billing": "Finance",
        "Technical": "Engineering",
        "General": "Help Desk"
    }

    return routing.get(category)