
# System Architecture

## 1. Business Objective

Support customer service teams by transforming
unstructured requests into structured, prioritized
and reviewable support tickets.

## 2. Architecture Overview

The application consists of six logical layers:

| Layer | Implementation |
|---|---|
| Presentation | Streamlit |
| Validation | Pydantic |
| Orchestration | Processing Pipeline |
| AI Classification | Gemini API |
| Business Logic | Python Rules Engine |
| Persistence | SQLite |

## 3. Processing Flow

1. Receive a customer support request.
2. Validate the input using Pydantic.
3. Check for duplicate ticket IDs.
4. Send relevant ticket information to Gemini.
5. Validate the structured AI response.
6. Apply deterministic business rules.
7. Store the processed ticket in SQLite.
8. Present the results in the user interface.

## 4. Design Decisions

### Multi-Label Classification

Each ticket may contain multiple categories.
Security-related issues take precedence over
less urgent issues during prioritization.

### Separation of Concerns

Validation, classification, business rules,
persistence and orchestration are implemented
as separate modules.

### Reliability

- API timeouts and limited retries
- Custom exceptions
- Structured output validation
- Duplicate ticket ID detection
- Database transactions
- Automatic schema migration

### Security and Privacy

- API credentials stored in environment variables
- Parameterized SQL queries
- Data minimization in API requests
- Customer messages treated as untrusted input
- Fictional customer data for demonstration

## 5. Testing Strategy

The automated test suite contains 18 tests
covering classification, business rules,
database operations and pipeline integration.

External AI responses are mocked during testing.

The application was also manually tested
using live AI requests and dashboard interactions.

## 6. Scope and Limitations

This application is a portfolio MVP,
not a production-ready support system.

Authentication, concurrent processing,
comprehensive AI accuracy evaluation and
production deployment are outside its scope.
