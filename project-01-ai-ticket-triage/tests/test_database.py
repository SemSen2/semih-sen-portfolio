
import sqlite3
from contextlib import closing

from src.models import (
    SupportTicket,
    TicketClassification,
    TriageResult,
)

from src.database import (
    initialize_database,
    save_ticket,
    get_ticket,
)


def test_save_and_retrieve_ticket(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    ticket = SupportTicket(
        ticket_id="T-001",
        message="I have been charged twice.",
        channel="email",
    )

    classification = TicketClassification(
        categories=["billing", "technical"],
        summary="Duplicate charge.",
        sentiment="negative",
        missing_information=["transaction_id"],
    )

    triage = TriageResult(
        priority="high",
        requires_human_review=True,
        reason="Duplicate billing.",
    )

    save_ticket(
        ticket,
        classification,
        triage,
        db_path,
    )

    result = get_ticket("T-001", db_path)

    assert result is not None
    assert result["ticket_id"] == "T-001"
    assert result["categories"] == ["billing", "technical"]
    assert result["priority"] == "high"
    assert result["requires_human_review"] is True
    assert result["missing_information"] == ["transaction_id"]


def test_ticket_not_found(tmp_path):

    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    result = get_ticket("UNKNOWN", db_path)

    assert result is None


def test_database_migration(tmp_path):
    db_path = tmp_path / "legacy.db"

    initialize_database(db_path)

    # Simulate the old database structure.
    with closing(sqlite3.connect(db_path)) as conn:
        with conn:
            conn.execute("""
                ALTER TABLE tickets
                RENAME COLUMN categories TO category
            """)

            conn.execute("""
                INSERT INTO tickets (
                    ticket_id, message, created_at,
                    channel, category, summary,
                    sentiment, missing_information,
                    priority, requires_human_review, reason
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                "LEGACY-001",
                "I need help with my invoice.",
                "2026-12-01T10:00:00+00:00",
                "email",
                "billing",
                "Invoice question.",
                "neutral",
                "[]",
                "medium",
                1,
                "Billing request.",
            ))

    # Migrate the database twice.
    initialize_database(db_path)
    initialize_database(db_path)

    result = get_ticket("LEGACY-001", db_path)

    assert result is not None
    assert result["categories"] == ["billing"]
    assert result["priority"] == "medium"
    assert result["message"] == "I need help with my invoice."
