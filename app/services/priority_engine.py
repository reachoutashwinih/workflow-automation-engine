# services/priority_engine.py

def determine_priority(category):

    priority_map = {
        "Account Access": "High",
        "Billing": "Medium",
        "Technical": "High",
        "General": "Low"
    }

    return priority_map.get(category, "Low")