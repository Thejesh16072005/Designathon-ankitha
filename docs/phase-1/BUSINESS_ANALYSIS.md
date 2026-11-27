# Phase 1 — Business Analysis

## 1. Objective

Define the operational problem, bounded product scope, stakeholders, measurable outcomes, user personas, constraints, and implementation-ready requirements for the AI Disruption Recovery & Asset Response Orchestrator.

The business blueprint establishes a multi-agent AI platform that moves from event detection through impact analysis, recovery planning, controller approval, execution, notification, and continuous replanning.

## 2. Business Context

Modern airports and rail operations face tightly coupled disruptions: severe weather can close runways, which delays flights, separates crews from duty rotations, strands passengers, overbooks rebooking inventory, and destabilizes connecting journeys. An orchestrator must correlate operational, passenger, crew, and asset signals before a human controller can approve an executable recovery plan.

## 3. Problem Statement

Operations teams currently react across disconnected weather, airport operations, flight, crew, maintenance, and communication systems. This causes slow impact discovery, inconsistent recommendations, duplicated work, weak passenger personalization, delayed work orders, and insufficient auditability.

## 4. Product Vision

Provide one control plane that:

1. Detects and deduplicates disruptions.
2. Quantifies operational, passenger, crew, asset, and financial impact.
3. Generates at least three explainable recovery alternatives.
4. Requires authorized human approval before execution.
5. Creates maintenance work orders and traveler notifications.
6. Recalculates continuously as weather, asset state, schedules, and inventories change.
7. Produces an immutable, reviewable decision trail.

## 5. In Scope

- Weather, runway, rail signal, asset health, and engine-failure event ingestion.
- Severity classification and disruption deduplication.
- Flight, train, passenger, crew, connection, VIP, and missed-connection impact analysis.
- Cost, operational impact, passenger impact, risk, confidence, reasoning, and trade-off calculations.
- A minimum of three recovery options per significant disruption.
- Root-cause diagnosis, technician recommendation, repair-window estimation, and work-order creation.
- Email, SMS, and WhatsApp notification channels.
- Multilingual, personalized passenger communications.
- Controller approval, rejection, and override workflow.
- Dynamic replanning and disruption history.
- Traveler delay, rebooking, refund, and alternate-route self-service.
- Command center, disruption, impact, recovery, approval, notification, maintenance, traveler, and analytics views.
- JWT authentication, RBAC, audit logging, API validation, and tenant-safe design.
- Docker deployment and CI/CD.

## 6. Out of Scope for the MVP

- Direct write-back to legacy airline or railway departure-control systems.
- Real airline ticket issuance or real payment/refund execution.
- Automatic regulatory approval or safety certification.
- Real SMS/WhatsApp provider settlement (providers are abstracted behind adapters).
- Final autonomous execution of irreversible operational changes.
- Full voice telephony, but a voice integration boundary may be added as a bonus.

## 7. Key Stakeholders

| Stakeholder | Responsibility | Primary Need |
|---|---|---|
| Operations Controller | Own operational recovery decisions | Explainable options and fast approval |
| Duty Manager | Enterprise escalation and governance | Severity, KPIs, and audit evidence |
| Maintenance Manager | Maintain assets and work capacity | Diagnosis and feasible repair windows |
| Ground/Airport Operations | Execute approved plans | Accurate operational assignments |
| Crew Scheduler | Resolve crew availability and duty limits | Crew impact and replacement options |
| Passenger Care Agent | Support travelers | Passenger needs and personalized rebooking |
| Passenger/Traveler | Understand disruption and choose options | Clear alternatives in preferred language |
| Platform/SRE | Availability and operations | Observability and resilience |
| Security Officer | Identity and controls | RBAC, least privilege, auditability |
| Product Owner/Judge | Demonstrate outcomes | Complete scenario and measurable value |

## 8. Success Outcomes

- Detection to disruption record in under 10 seconds for an ingested high-severity event.
- Impact analysis available in under 60 seconds for the demo data volume.
- At least three recovery plans generated for each plan-qualified disruption.
- 100% of executed recommendations include controller identity and decision reason.
- 100% of work orders and notifications retain correlation and audit IDs.
- No destructive or operational action occurs without controller approval.
- Dashboard reflects replanning state within 5 seconds of a condition update.

## 9. Assumptions

- Demo deployments use PostgreSQL, Redis, FastAPI, and mock external feeds.
- External provider credentials are optional and fallback simulators are available.
- Passenger communications and bookings are simulated unless provider adapters are configured.
- Schedules and inventory are snapshot data with deterministic seed timestamps.
- Human approval is mandatory for all operationally actionable plans.

## 10. Constraints

- Mandatory React/TypeScript/Vite/Tailwind/Redux Toolkit/React Query/Recharts frontend.
- Mandatory FastAPI/Python/SQLAlchemy/Alembic/PostgreSQL backend.
- Redis required for cache and workflow messaging.
- LangGraph required for agent orchestration; LangChain may be used for model and tool abstractions.
- Azure OpenAI or OpenAI must be optional so local deterministic/demo mode remains available.
- The system must be deployable through Docker Compose.

## 11. Chennai Storm Demo Scenario

At 18:00 local time, a severe storm closes runway R1 at Chennai Airport. Weather, airport operations, flight schedules, passenger bookings, crew rosters, and asset health are ingested. The platform creates a disruption, identifies affected flights and passengers, calculates missed connections and VIP counts, creates at least three plans, creates a maintenance work order, asks the controller for approval, sends approved personalized notifications, and replans if R1 reopening or capacity changes.

## 12. High-Level Process

```mermaid
flowchart LR
    A[External Feeds] --> B[Disruption Detection Agent]
    B --> C[Impact Analysis Agent]
    C --> D[Recovery Planning Agent]
    D --> E[Maintenance Agent]
    D --> F[Controller Approval]
    E --> F
    F -->|Approved| G[Notification Agent]
    F -->|Rejected/Overridden| H[Audit + Replanning]
    G --> I[Execution Tracking]
    I --> J[Replanning Agent]
    J -->|Conditions changed| C
```
