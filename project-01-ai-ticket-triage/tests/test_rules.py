
from src.models import (
    SupportTicket,
    TicketClassification,
    Priority,
)
from src.rules import determine_triage


def test_duplicate_billing():
    ticket = SupportTicket(
        ticket_id="T-001",
        message="I have been charged twice.",
        channel="email",
    )

    classification = TicketClassification(
        categories=["billing"],
        summary="Duplicate charge.",
        sentiment="negative",
    )

    result = determine_triage(ticket, classification)

    assert result.priority == Priority.HIGH
    assert result.requires_human_review is True


def test_security_incident():
    ticket = SupportTicket(
        ticket_id="T-002",
        message="Someone accessed my account.",
        channel="chat",
    )

    classification = TicketClassification(
        categories=["general"],
        summary="Customer reports account access.",
        sentiment="negative",
    )

    result = determine_triage(ticket, classification)

    assert result.priority == Priority.CRITICAL
    assert result.requires_human_review is True


def test_general_question():
    ticket = SupportTicket(
        ticket_id="T-003",
        message="What are your opening hours?",
        channel="email",
    )

    classification = TicketClassification(
        categories=["general"],
        summary="Customer asks about opening hours.",
        sentiment="neutral",
    )

    result = determine_triage(ticket, classification)

    assert result.priority == Priority.LOW
    assert result.requires_human_review is False


def test_technical_issue():
    # Arrange
    ticket = SupportTicket(
        ticket_id="T-004",
        message="My dashboard is not loading.",
        channel="email",
    )

    classification = TicketClassification(
        categories=["technical"],
        summary="Customer cannot load the dashboard.",
        sentiment="negative",
    )

    # Act
    result = determine_triage(ticket, classification)

    # Assert
    assert result.priority == Priority.MEDIUM
    assert result.requires_human_review is False


def test_multiple_issues():

    ticket = SupportTicket(
        ticket_id="T-005",
        message=(
            "My dashboard is not loading. "
            "I have also been charged twice."
        ),
        channel="email",
    )

    classification = TicketClassification(
        categories=["technical", "billing"],
        summary="Dashboard failure and duplicate billing.",
        sentiment="negative",
    )

    result = determine_triage(ticket, classification)

    assert result.priority == Priority.HIGH
    assert result.requires_human_review is True


def test_security_takes_precedence():

    ticket = SupportTicket(
        ticket_id="T-006",
        message=(
            "I was charged twice. "
            "I believe someone obtained my login credentials."
        ),
        channel="email",
    )

    classification = TicketClassification(
        categories=["billing", "security"],
        summary="Duplicate billing and compromised credentials.",
        sentiment="negative",
    )

    result = determine_triage(ticket, classification)

    assert result.priority == Priority.CRITICAL
    assert result.requires_human_review is True
