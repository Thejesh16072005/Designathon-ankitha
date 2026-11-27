# System Architecture

## Logical Architecture

React command center → FastAPI API gateway → LangGraph orchestration → agents → PostgreSQL/Redis/providers.

## Agent Graph

`Detection → Impact Analysis → Recovery Planning → Maintenance ↘ Controller Approval → Notification → Replanning`

## Components

- Detection: weather, runway, rail signal, asset and engine events.
- Impact: flight/passenger/crew/connection calculations.
- Planning: three explainable recovery alternatives.
- Maintenance: RCA, diagnosis and work orders.
- Notification: Email, SMS and WhatsApp adapters.
- Replanning: condition-triggered graph rerun and history.

## Security

JWT, role-based controller/maintenance/admin/passenger access, audit logs, input validation, CORS and correlation IDs.

## Deployment

Docker Compose for PostgreSQL, Redis, FastAPI and Nginx-served React. Production should use managed PostgreSQL/Redis and secrets manager.
