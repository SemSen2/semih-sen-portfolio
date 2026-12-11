
from uuid import uuid4

from src.models import SupportTicket
from src.pipeline import process_ticket, DuplicateTicketError
from src.classifier import ClassificationError
from src.database import get_ticket


ticket = SupportTicket(
    ticket_id=str(uuid4()),
    subject="Duplicate billing",
    message="I have been charged twice this month.",
    channel="email",
)

try:
    classification, triage = process_ticket(ticket)

    print("\nTicket processed successfully!")

    print("\nAI Classification:")
    print(classification.model_dump_json(indent=2))

    print("\nTriage Result:")
    print(triage.model_dump_json(indent=2))

    print("\nStored database record:")
    print(get_ticket(ticket.ticket_id))

except (ClassificationError, DuplicateTicketError) as error:
    print(f"Processing failed: {error}")
