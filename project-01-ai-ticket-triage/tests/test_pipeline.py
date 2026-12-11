
import pytest

from src.models import SupportTicket, TicketClassification
from src.pipeline import process_ticket, DuplicateTicketError
from src.classifier import ClassificationError
from src.database import get_ticket


@pytest.fixture
def ticket():
    return SupportTicket(
        ticket_id="T-001",
        message="I have been charged twice.",
        channel="email",
    )


@pytest.fixture
def mock_classification(monkeypatch):
    classification = TicketClassification(
        categories=["billing"],
        summary="Duplicate charge.",
        sentiment="negative",
        missing_information=["transaction_id"],
    )

    monkeypatch.setattr(
        "src.pipeline.classify_ticket",
        lambda ticket: classification,
    )


def test_successful_pipeline(
    ticket, tmp_path, mock_classification
):
    db_path = tmp_path / "test.db"

    classification, triage = process_ticket(ticket, db_path)

    stored = get_ticket(ticket.ticket_id, db_path)

    assert [c.value for c in classification.categories] == ["billing"]
    assert triage.priority.value == "high"
    assert stored is not None
    assert stored["priority"] == "high"
    assert stored["categories"] == ["billing"]


def test_duplicate_ticket(
    ticket, tmp_path, mock_classification
):
    db_path = tmp_path / "test.db"

    process_ticket(ticket, db_path)

    with pytest.raises(DuplicateTicketError):
        process_ticket(ticket, db_path)


def test_failed_classification(
    ticket, tmp_path, monkeypatch
):
    db_path = tmp_path / "test.db"

    def failing_classifier(ticket):
        raise ClassificationError("Simulated API error.")

    monkeypatch.setattr(
        "src.pipeline.classify_ticket",
        failing_classifier,
    )

    with pytest.raises(ClassificationError):
        process_ticket(ticket, db_path)

    assert get_ticket(ticket.ticket_id, db_path) is None
