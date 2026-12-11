
from src.models import SupportTicket, TicketClassification
from src.rules import determine_triage
from src.database import (
    initialize_database,
    save_ticket,
    get_ticket,
)


SAMPLE_TICKETS = [
    (
        "Duplicate payment",
        "I have been charged twice this month.",
        ["billing"],
    ),
    (
        "Dashboard unavailable",
        "My dashboard is not loading.",
        ["technical"],
    ),
    (
        "Security incident",
        "Someone accessed my account.",
        ["security", "account_access"],
    ),
    (
        "Opening hours",
        "What are your customer support opening hours?",
        ["general"],
    ),
    (
        "Invoice request",
        "I need a copy of my latest invoice.",
        ["billing"],
    ),
    (
        "Login problem",
        "I cannot log in to my account.",
        ["account_access"],
    ),
    (
        "Multiple issues",
        "My dashboard is not loading and I was charged twice.",
        ["technical", "billing"],
    ),
    (
        "Compromised account",
        "Someone accessed my account and I was charged twice.",
        ["security", "billing", "account_access"],
    ),
]


def seed_database():

    initialize_database()

    created = 0

    for index, (subject, message, categories) in enumerate(
        SAMPLE_TICKETS, start=1
    ):

        ticket_id = f"DEMO-{index:03d}"

        if get_ticket(ticket_id) is not None:
            continue

        ticket = SupportTicket(
            ticket_id=ticket_id,
            subject=f"[Demo] {subject}",
            message=message,
            channel="email",
        )

        classification = TicketClassification(
            categories=categories,
            summary=message,
            sentiment=(
                "neutral" if index in (4, 5) else "negative"
            ),
        )

        triage = determine_triage(
            ticket, classification
        )

        save_ticket(ticket, classification, triage)

        created += 1

    print(f"{created} demo tickets created.")


if __name__ == "__main__":
    seed_database()
