
import sqlite3
import json

from pathlib import Path
from contextlib import closing

from src.models import (
    SupportTicket,
    TicketClassification,
    TriageResult,
)


DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "tickets.db"
)


def initialize_database(db_path=DB_PATH):
    """Create or migrate the database."""

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(db_path)) as conn:
        with conn:
            conn.execute("BEGIN")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    customer_id TEXT,
                    subject TEXT,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    categories TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    sentiment TEXT NOT NULL,
                    missing_information TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    requires_human_review INTEGER NOT NULL,
                    reason TEXT NOT NULL
                )
            """)

            columns = [
                row[1]
                for row in conn.execute(
                    "PRAGMA table_info(tickets)"
                ).fetchall()
            ]

            # Migrate legacy single-label tickets.
            if "category" in columns:
                conn.execute("""
                    ALTER TABLE tickets
                    RENAME COLUMN category TO categories
                """)

                conn.execute("""
                    UPDATE tickets
                    SET categories = json_array(categories)
                """)


def save_ticket(
    ticket: SupportTicket,
    classification: TicketClassification,
    triage: TriageResult,
    db_path=DB_PATH,
):
    """Store a processed ticket."""

    with closing(sqlite3.connect(db_path)) as conn:
        with conn:
            conn.execute("""
                INSERT INTO tickets (
                    ticket_id,
                    customer_id,
                    subject,
                    message,
                    created_at,
                    channel,
                    categories,
                    summary,
                    sentiment,
                    missing_information,
                    priority,
                    requires_human_review,
                    reason
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticket.ticket_id,
                ticket.customer_id,
                ticket.subject,
                ticket.message,
                ticket.created_at.isoformat(),
                ticket.channel.value,
                json.dumps([
                    category.value
                    for category in classification.categories
                ]),
                classification.summary,
                classification.sentiment.value,
                json.dumps(classification.missing_information),
                triage.priority.value,
                int(triage.requires_human_review),
                triage.reason,
            ))


def get_ticket(ticket_id: str, db_path=DB_PATH):
    """Retrieve a ticket by its ID."""

    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row

        row = conn.execute(
            "SELECT * FROM tickets WHERE ticket_id = ?",
            (ticket_id,),
        ).fetchone()

        if row is None:
            return None

        result = dict(row)

        result["categories"] = json.loads(
            result["categories"]
        )

        result["missing_information"] = json.loads(
            result["missing_information"]
        )

        result["requires_human_review"] = bool(
            result["requires_human_review"]
        )

        return result


def list_tickets(db_path=DB_PATH):
    """Retrieve all processed tickets."""

    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT
                ticket_id,
                created_at,
                subject,
                categories,
                priority,
                sentiment,
                requires_human_review,
                summary
            FROM tickets
            ORDER BY created_at DESC
        """).fetchall()

        results = []

        for row in rows:
            result = dict(row)

            result["categories"] = json.loads(
                result["categories"]
            )

            result["requires_human_review"] = bool(
                result["requires_human_review"]
            )

            results.append(result)

        return results
