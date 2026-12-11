
# AI Support Ticket Triage System

An AI-assisted support operations application that
classifies, prioritizes and organizes customer support
tickets using structured LLM outputs and deterministic
business rules.

## Business Problem

Customer support teams receive unstructured requests
that require manual classification and prioritization.

A single request may contain multiple issues, including
critical security incidents that could be overlooked
during manual triage.

This project explores how AI-assisted classification
can support a structured and reviewable triage workflow.

## Key Features

- AI-powered multi-label ticket classification
- Automatic summarization and sentiment analysis
- Identification of missing customer information
- Rule-based prioritization and escalation
- Human review flags for sensitive cases
- Persistent storage using SQLite
- Automatic database schema migration
- Interactive support dashboard with KPIs and filters
- API timeout, retry and error handling
- 18 automated tests
- Reproducible fictional demo data

## Application Screenshots

### Ticket Classification

![Ticket Classification](docs/screenshots/classification.png)

### Support Dashboard

![Support Dashboard](docs/screenshots/dashboard.png)

## Architecture

```mermaid
flowchart TD
    A[Streamlit UI] --> B[Pydantic Validation]
    B --> C[Processing Pipeline]
    C --> D[Gemini Classification]
    D --> E[Structured Output Validation]
    E --> F[Python Business Rules]
    F --> G[SQLite Database]
    G --> H[Support Dashboard]
```

The application separates AI-based interpretation
from deterministic business decisions.

The LLM identifies relevant categories, summarizes
the request and extracts missing information.
Python business rules determine the final priority
and whether human review is required.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application and business logic |
| Gemini API | AI classification |
| Pydantic | Data validation |
| SQLite | Persistent storage |
| Streamlit | User interface and dashboard |
| Pytest | Automated testing |

## Project Structure

```text
project-01-ai-ticket-triage/
├── src/
│   ├── models.py
│   ├── classifier.py
│   ├── rules.py
│   ├── database.py
│   └── pipeline.py
├── tests/
├── docs/
├── app.py
├── seed_data.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

The project was developed and tested using Python 3.14
on macOS.

Clone the repository:

```bash
git clone https://github.com/SemSen2/semih-sen-portfolio.git
cd semih-sen-portfolio/project-01-ai-ticket-triage
```

Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a local configuration file:

```bash
cp .env.example .env
```

Add your Gemini API key to the `.env` file.
Configure a supported Gemini model.

Never commit your API credentials.

## Running the Application

Generate fictional demonstration data:

```bash
python seed_data.py
```

Start the application:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

The dashboard can be explored using seeded data
without making live AI requests. New AI classifications
require a valid Gemini API key.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The project currently contains 18 passing tests
covering:

- Business rules and multi-label prioritization
- AI response validation
- API error handling
- Database persistence and migration
- Duplicate ticket detection
- Pipeline integration

External API responses are mocked during automated
tests to ensure reproducible execution without
network requests.

## Design Decisions

### AI-Assisted, Not AI-Controlled

The LLM interprets unstructured customer requests.
Final prioritization is controlled by explicit Python
business rules.

### Multi-Label Classification

A ticket may contain multiple independent issues.
The original single-label design was extended after
exploratory testing revealed that secondary issues
could be overlooked.

### Modular Architecture

Classification, validation, business logic and
persistence are separated into independent modules
to improve maintainability and testability.

### SQLite for the MVP

SQLite provides persistent relational storage
without requiring a dedicated database server.

## Current Limitations

- Classification accuracy depends on the external LLM.
- Business rules use simplified keyword-based heuristics.
- The system has not been evaluated on a labeled
  real-world support ticket dataset.
- Failed classifications are not persisted for retry.
- Duplicate detection is based on ticket IDs rather
  than semantic similarity.
- Authentication and production deployment are
  outside the current scope.
- Only fictional customer data should be used.

## Development Approach

This project was developed using AI-assisted
programming, with an emphasis on understanding
architecture, business logic, testing, debugging
and iterative improvement.

## Author

Semih Sen

B.Sc. Informatics Student — RWTH Aachen University

Interests: AI automation, data analytics and
technical product management.
