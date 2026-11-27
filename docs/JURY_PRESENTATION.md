# Jury Presentation Guide

## 1. 30-Second Pitch

The AI Disruption Recovery & Asset Response Orchestrator is an enterprise control plane that turns a transportation disruption into an explainable, approved, auditable recovery action. It combines live event detection, cascading impact analysis, multi-agent recovery planning, maintenance coordination, controller approval, passenger communication, and dynamic replanning.

The platform does not replace human judgment. It helps controllers make faster, safer decisions by calculating options, exposing trade-offs, and preserving a complete audit trail.

## 2. Business Problem

A severe storm can simultaneously affect runways, flights, crew, passenger connections, assets, and maintenance capacity. Operations teams usually work across disconnected systems, causing slow impact discovery and inconsistent decisions.

This platform provides one operational view and one decision workflow across weather, flight operations, maintenance, and passenger care.

## 3. Demo Story

1. Open the application. The Chennai storm scenario initializes automatically.
2. The Command Center shows the active MAA Runway R1 disruption, critical severity, weather, asset health, flight status, and operational KPIs.
3. Impact Analysis identifies 17 affected flights, 650 affected passengers, 46 affected crew, 83 missed connections, and 20 VIP passengers.
4. The Recovery Planner generates three plans:
   - Option A: Divert and reaccommodate passengers; highest passenger protection and 91% confidence.
   - Option B: Hold departures and use alternate runway R2; lower cost and faster restoration, but dependent on weather and crew duty limits.
   - Option C: Cancel low-load rotations and proactively rebook; lowest operational complexity, but greater passenger goodwill impact.
5. Maintenance creates a runway asset work order, probable root-cause diagnosis, technician recommendation, and 75-minute repair estimate.
6. The Controller Approval view requires a documented human approve, reject, or override decision.
7. Approval creates a decision audit entry and queues personalized, multilingual passenger notifications.
8. Trigger Replan after runway R1 reopening. The system updates disruption state and recalculates every recovery plan.

## 4. Technology Explanation

- React, TypeScript, Vite and TailwindCSS provide the responsive command-center experience.
- Redux Toolkit manages client state, while React Query manages API caching and refresh behavior.
- Recharts visualizes operational trends and decision analytics.
- FastAPI provides typed asynchronous APIs and role-based endpoints.
- Pydantic validates API requests and responses.
- SQLAlchemy and Alembic support PostgreSQL schema and migration design.
- SQLite is used as the local dummy database for immediate demonstration.
- Redis is reserved for caching, event coordination and distributed workflow state.
- LangGraph orchestrates the detection, impact, planning, maintenance, notification, and replanning agents.
- OpenAI/Azure OpenAI integration is optional; deterministic demo logic guarantees the scenario works without credentials.
- Docker and Docker Compose provide repeatable deployment boundaries.

## 5. Multi-Agent Design

### Disruption Detection Agent

Consumes weather, runway, rail signal, asset-health, and engine-failure signals. It deduplicates events and assigns severity.

### Impact Analysis Agent

Correlates flights, passengers, bookings, crew, missed connections, VIP passengers, and asset constraints into a 0–100 impact score.

### Recovery Planning Agent

Generates at least three alternatives, each with cost, operational impact, passenger impact, risk, confidence, reasoning, trade-offs, and a human-readable explanation.

### Maintenance Agent

Performs root-cause analysis, diagnosis, technician recommendation, work-order creation, and repair-window estimation.

### Notification Agent

Produces personalized, multilingual Email, SMS, and WhatsApp messages.

### Replanning Agent

Detects condition changes, regenerates recommendations, and preserves disruption history.

## 6. Human-in-the-Loop Governance

No destructive or irreversible operational action is executed without authorization. Controllers can approve a plan, reject it, or override it with a recorded reason. Every decision, actor, entity, timestamp, and audit event is correlated.

## 7. Security and Operations

The system uses JWT authentication, role-based authorization, Pydantic input validation, CORS controls, audit logging, correlation IDs, and secrets configuration. Production deployment should additionally use TLS, a secret manager, managed PostgreSQL/Redis, provider IAM, database encryption, and immutable audit storage.

## 8. Measured Outcomes

- Detection, impact, and plan generation completes in seconds for demo-scale data.
- The demo maintains 100 flights, 5,000 passengers, 500 crew, and 50 assets.
- Three explainable recovery options are produced for every significant scenario.
- Every recovery option exposes cost, risk, confidence, operational impact, passenger impact, and trade-offs.
- Human approval is mandatory before execution actions.

## 9. Judge Demonstration Sequence

Recommended 5-minute presentation:

1. **0:00–0:45** – Open Command Center and describe the Chennai storm.
2. **0:45–1:30** – Show affected flights, passengers, crew, VIPs, and missed connections.
3. **1:30–2:30** – Compare recovery Options A, B, and C.
4. **2:30–3:15** – Open Maintenance and explain root cause and work-order generation.
5. **3:15–4:00** – Approve one plan and explain the audit and passenger notification flow.
6. **4:00–4:45** – Trigger dynamic replanning after runway reopening.
7. **4:45–5:00** – Summarize business and technical value.

## 10. Closing Statement

This is not only a disruption dashboard. It is a governed decision system that converts uncertainty into evidence, coordinated action, human approval, traveler communication, and continuous re-evaluation.
