
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    """Common validation settings for all project models."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


class TicketChannel(str, Enum):
    EMAIL = "email"
    CHAT = "chat"
    PHONE = "phone"


class TicketCategory(str, Enum):
    BILLING = "billing"
    TECHNICAL = "technical"
    ACCOUNT_ACCESS = "account_access"
    SECURITY = "security"
    GENERAL = "general"
    OTHER = "other"


class Sentiment(str, Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SupportTicket(StrictModel):
    """Original information provided by the customer."""

    ticket_id: str = Field(min_length=1)
    customer_id: str | None = None
    subject: str | None = Field(default=None, max_length=200)
    message: str = Field(min_length=1)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    channel: TicketChannel



class TicketClassification(StrictModel):
    """Information extracted from the ticket by the AI."""

    categories: list[TicketCategory] = Field(min_length=1)
    summary: str = Field(min_length=1, max_length=300)
    sentiment: Sentiment
    missing_information: list[str] = Field(default_factory=list)



class TriageResult(StrictModel):
    """Final result determined by Python business rules."""

    priority: Priority
    requires_human_review: bool
    reason: str = Field(min_length=1)

