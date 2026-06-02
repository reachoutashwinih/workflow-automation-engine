# services/classifier.py

def classify_issue(message):

    text = message.lower()

    if "login" in text:
        return "Account Access"

    elif "payment" in text:
        return "Billing"

    elif "error" in text:
        return "Technical"

    return "General"