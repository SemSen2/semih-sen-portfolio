
from src.models import (
    SupportTicket,
    TicketClassification,
    TriageResult,
)

from src.classifier import classify_ticket
from src.rules import determine_triage

from src.database import (
    DB_PATH,
    initialize_database,
    save_ticket,
    get_ticket,
)


class DuplicateTicketError(Exception):
    """Raised when a ticket already exists."""
    pass


def process_ticket(
    ticket: SupportTicket,
    db_path=DB_PATH,
) -> tuple[TicketClassification, TriageResult]:

    initialize_database(db_path)

    if get_ticket(ticket.ticket_id, db_path) is not None:
        raise DuplicateTicketError(
            f"Ticket {ticket.ticket_id} already exists."
        )

    classification = classify_ticket(ticket)

    triage = determine_triage(ticket, classification)

    save_ticket(ticket, classification, triage, db_path)

    return classification, triage
