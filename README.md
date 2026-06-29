# Workflow Automation Engine

A lightweight ticket triage and routing MVP built with FastAPI. This repository demonstrates a simple integration-ready workflow engine for classifying incoming tickets, determining priority, assigning the right team, and persisting workflow state for audit and handoff.

## Overview

This engine is designed for Integration and Solution Architects evaluating proof-of-concept automation for customer support or service operations.

Key capabilities:
- Accepts ticket payloads through a REST API.
- Applies rule-based issue classification.
- Maps categories to priority and team assignment.
- Records workflow state transitions in an append-only JSON audit log.
- Separates business rules into discrete service components for easy extension.

## Architecture Summary

The architecture is intentionally simple and modular:
- `FastAPI` handles HTTP request/response contracts.
- `Pydantic` enforces the ticket data model.
- A workflow orchestration layer executes a sequential ticket processing pipeline.
- Service modules encapsulate classification, priority, and routing logic.
- A state store persists ticket lifecycle events to `workflow_state.json`.

### System Architecture

```mermaid
flowchart TD
    A[Client / Integration] -->|POST /process-ticket| B[FastAPI REST API]
    B --> C[Ticket Workflow Orchestrator]
    C --> D[Classifier Service]
    C --> E[Priority Engine]
    C --> F[Routing Engine]
    C --> G[State Store]
    G --> H[workflow_state.json]
    C -->|response| B
    B --> A
    classDef service fill:#e8f4ff,stroke:#2b7cff,stroke-width:1px;
    class B,C,D,E,F,G service;
```

## Architect Flow Diagram

This diagram maps the key integration points and responsibilities a Solution Architect would use when presenting the system design.

```mermaid
flowchart LR
    A[External System / Client] -->|HTTP POST| B[API Gateway / Ingress]
    B -->|Auth & Validation| C[FastAPI Application]
    C --> D[Ticket Workflow Orchestrator]
    D --> E[Classifier Service]
    D --> F[Priority Engine]
    D --> G[Routing Engine]
    D --> H[State Store]
    H --> I[workflow_state.json]
    C -->|Response| B
    B -->|Forwarded response| A
    classDef integration fill:#dff6dd,stroke:#2f8f3f,stroke-width:1px;
    classDef workflow fill:#e8f4ff,stroke:#2b7cff,stroke-width:1px;
    class B,C integration;
    class D,E,F,G,H workflow;
```

## Design and Implementation Decisions

- **Separation of concerns**: Business logic is split across service modules (`classifier`, `priority_engine`, `routing_engine`) so rules can evolve independently.
- **MVP-first persistence**: `workflow_state.json` is a simple append-only audit store. It is suitable for prototype validation and can be replaced by a relational or document database in later phases.
- **Deterministic workflow**: Ticket processing is sequential and synchronous, ensuring predictable state transitions and easier debugging in a POC.
- **Resilient execution wrapper**: `safe_execute` retries workflow execution up to three times on transient failures.
- **Contract-driven API**: `Ticket` is defined as a `Pydantic` model, which makes payload validation explicit and integration-friendly.
- **Extensibility path**: Each service can be replaced by machine learning, external orchestration, or rules engine components without changing the overall workflow contract.

## Project Structure

```text
app/
  main.py                 # FastAPI application and public endpoint
  models/
    ticket.py             # Ticket schema and validation model
  workflows/
    ticket_workflow.py    # Workflow orchestration and state transition logic
  services/
    classifier.py         # Issue classification rules
    priority_engine.py    # Priority mapping rules
    routing_engine.py     # Team assignment rules
  storage/
    state_store.py        # Simple JSON-based workflow state persistence
workflow_state.json        # Persisted ticket state history
requirements.txt           # Python dependencies
README.md                  # Architecture and API documentation
```

## API Reference

### `POST /process-ticket`

Processes a ticket through the workflow and returns the resolved classification, priority, and team assignment.

Request body:

```json
{
  "ticket_id": 123,
  "customer": "Acme Corp",
  "message": "I cannot login to my account"
}
```

Response success:

```json
{
  "status": "SUCCESS",
  "data": {
    "ticket_id": 123,
    "category": "Account Access",
    "priority": "High",
    "assigned_team": "Support",
    "processing_log": ["RECEIVED", "CLASSIFIED", "PRIORITIZED", "ROUTED", "COMPLETED"]
  }
}
```

Response failure:

```json
{
  "status": "FAILED",
  "error": "<error details>"
}
```

Example command:

```bash
uvicorn app.main:app --reload
curl -X POST http://127.0.0.1:8000/process-ticket \
  -H "Content-Type: application/json" \
  -d '{"ticket_id": 1, "customer": "Acme", "message": "payment failed"}'
```

## Auth Flow (Conceptual)

This MVP does not implement authentication, but an architect should consider the following integration pattern:

```mermaid
sequenceDiagram
    participant Client
    participant API_Gateway
    participant App_API
    participant Ticket_Workflow

    Client->>API_Gateway: Send request + API key / JWT
    API_Gateway->>App_API: Validate token
    App_API->>Ticket_Workflow: Forward approved request
    Ticket_Workflow->>App_API: Return processing result
    App_API->>API_Gateway: Response payload
    API_Gateway->>Client: Success / failure
```

## Data Aggregation Sequence

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Workflow
    participant Classifier
    participant PriorityEngine
    participant RoutingEngine
    participant StateStore

    Client->>FastAPI: POST /process-ticket
    FastAPI->>Workflow: process_ticket(ticket)
    Workflow->>StateStore: update_ticket_state(RECEIVED)
    Workflow->>Classifier: classify_issue(message)
    Workflow->>StateStore: update_ticket_state(CLASSIFIED)
    Workflow->>PriorityEngine: determine_priority(category)
    Workflow->>StateStore: update_ticket_state(PRIORITIZED)
    Workflow->>RoutingEngine: assign_team(category)
    Workflow->>StateStore: update_ticket_state(ROUTED)
    Workflow->>StateStore: update_ticket_state(COMPLETED)
    Workflow->>FastAPI: return result
    FastAPI->>Client: response
```

## Limitations and MVP Focus

This repository is intentionally scoped as an early-stage prototype for solution validation:

- No built-in authentication or authorization.
- JSON file persistence is for prototyping, not high-scale operations.
- Classification, priority, and routing are rule-based keyword mappings.
- Single-threaded, synchronous request processing without event-driven scaling.
- No observability, monitoring, or operational telemetry built in.

These limitations are typical for an MVP and keep the design simple enough to validate integration concepts quickly. The implementation provides a strong foundation for incremental improvements such as service-level security, database-backed state, advanced routing rules, and distributed execution.

## Next Evolutionary Steps

- Add API key or OAuth2 / JWT authentication.
- Replace `workflow_state.json` with a managed database or audit store.
- Externalize classification and routing rules as policy definitions or ML models.
- Add async processing, retry policies, and idempotent handling.
- Add metrics and tracing for production readiness.

## Running the Application

Install dependencies and run:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then POST to `/process-ticket` using the API reference above.
