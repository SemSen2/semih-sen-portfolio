
from src.models import (
    Priority,
    SupportTicket,
    TicketCategory,
    TicketClassification,
    TriageResult,
)


SECURITY_KEYWORDS = (
    "unauthorized access",
    "account hacked",
    "someone accessed my account",
    "stolen password",
)


def determine_triage(
    ticket: SupportTicket,
    classification: TicketClassification,
) -> TriageResult:
    """
    Determine ticket priority using deterministic business rules.
    """

    ticket_text = (
        f"{ticket.subject or ''} {ticket.message}"
    ).casefold()

    # Rule 1: Potential security incidents always need urgent review.
    has_security_signal = (
        TicketCategory.SECURITY in classification.categories
        or any(
            keyword in ticket_text
            for keyword in SECURITY_KEYWORDS
        )
    )

    if has_security_signal:
        return TriageResult(
            priority=Priority.CRITICAL,
            requires_human_review=True,
            reason="Potential security incident requires immediate review.",
        )

    # Rule 2: Duplicate billing requires manual investigation.
    if TicketCategory.BILLING in classification.categories:
        has_duplicate_charge = any(
            keyword in ticket_text
            for keyword in ("charged twice", "duplicate", "double charged")
        )

        if has_duplicate_charge:
            return TriageResult(
                priority=Priority.HIGH,
                requires_human_review=True,
                reason="Duplicate billing requires manual investigation.",
            )

        return TriageResult(
            priority=Priority.MEDIUM,
            requires_human_review=True,
            reason="Billing request requires manual review.",
        )

    # Rule 3: Technical issues receive medium priority.
    if TicketCategory.TECHNICAL in classification.categories:
        return TriageResult(
            priority=Priority.MEDIUM,
            requires_human_review=False,
            reason="Technical issue requires investigation.",
        )

    # Default rule for all other categories.
    return TriageResult(
        priority=Priority.LOW,
        requires_human_review=False,
        reason="No high-priority condition was detected.",
    )
