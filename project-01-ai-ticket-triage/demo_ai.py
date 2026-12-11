
from time import perf_counter

from src.models import SupportTicket
from src.classifier import classify_ticket, ClassificationError
from src.rules import determine_triage


ticket = SupportTicket(
    ticket_id="T-1005",
    subject="Multiple customer issues",
    message=(
    "I have been charged twice this month. "
    "My dashboard is not loading. "
    "I believe someone obtained my login credentials."
    ),
    channel="email",
)

print("Analyzing ticket with AI...")

start = perf_counter()

try:
    classification = classify_ticket(ticket)

    triage = determine_triage(ticket, classification)

    print("\nAI Classification:")
    print(classification.model_dump_json(indent=2))

    print("\nBusiness Rules Result:")
    print(triage.model_dump_json(indent=2))

except ClassificationError as error:
    print(f"\nClassification failed: {error}")

finally:
    elapsed = perf_counter() - start
    print(f"\nProcessing time: {elapsed:.2f} seconds")
