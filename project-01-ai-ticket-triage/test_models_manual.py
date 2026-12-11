
from pydantic import ValidationError
from src.rules import determine_triage

from src.models import (
    SupportTicket,
    TicketClassification,
    TriageResult,
)


ticket = SupportTicket(
    ticket_id="T-1001",
    customer_id="C-42",
    subject="Duplicate billing",
    message="I have been charged twice this month.",
    channel="email",
)

classification = TicketClassification(
    categories=["billing"],
    summary="Customer reports a duplicate charge.",
    sentiment="negative",
)

triage = determine_triage(ticket, classification)

print("Ticket:")
print(ticket.model_dump_json(indent=2))

print("\nClassification:")
print(classification.model_dump_json(indent=2))

print("\nTriage result:")
print(triage.model_dump_json(indent=2))


# Test invalid input
try:
    SupportTicket(
        ticket_id="T-1002",
        message="Test message",
        channel="emali",
    )
except ValidationError as error:
    print("\nInvalid input was correctly rejected:")
    print(error)
