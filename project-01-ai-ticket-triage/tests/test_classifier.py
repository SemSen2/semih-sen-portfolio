
import json
from unittest.mock import Mock

import httpx2
import pytest

from src.models import SupportTicket, TicketCategory
from src.classifier import classify_ticket, ClassificationError


@pytest.fixture
def ticket():
    return SupportTicket(
        ticket_id="T-001",
        message="I have been charged twice.",
        channel="email",
    )


@pytest.fixture
def mock_client(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")

    client = Mock()

    monkeypatch.setattr(
        "src.classifier.genai.Client",
        lambda **kwargs: client,
    )

    return client


def test_valid_response(ticket, mock_client):
    response_data = {
        "categories": ["billing"],
        "summary": "Customer reports a duplicate charge.",
        "sentiment": "negative",
        "missing_information": ["transaction_id"],
    }

    mock_client.models.generate_content.return_value = Mock(
        text=json.dumps(response_data)
    )

    result = classify_ticket(ticket)

    assert result.categories == [TicketCategory.BILLING]
    assert result.missing_information == ["transaction_id"]


def test_invalid_response(ticket, mock_client):
    response_data = {
        "categories": ["invalid_category"],
        "summary": "Invalid classification.",
        "sentiment": "negative",
        "missing_information": [],
    }

    mock_client.models.generate_content.return_value = Mock(
        text=json.dumps(response_data)
    )

    with pytest.raises(ClassificationError):
        classify_ticket(ticket)


def test_empty_response(ticket, mock_client):
    mock_client.models.generate_content.return_value = Mock(
        text=""
    )

    with pytest.raises(ClassificationError):
        classify_ticket(ticket)


def test_network_timeout(ticket, mock_client):
    mock_client.models.generate_content.side_effect = (
        httpx2.ReadTimeout("Simulated timeout")
    )

    with pytest.raises(
        ClassificationError,
        match="AI request timed out.",
    ):
        classify_ticket(ticket)

def test_missing_api_key(ticket, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(ClassificationError):
        classify_ticket(ticket)

def test_connection_error(ticket, mock_client):
    mock_client.models.generate_content.side_effect = (
        httpx2.ConnectError("Simulated connection failure")
    )

    with pytest.raises(
        ClassificationError,
        match="Could not connect to the AI service.",
    ):
        classify_ticket(ticket)