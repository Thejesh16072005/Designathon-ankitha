# Complete Application Flow

## 1. Application Entry

The React command center opens on `http://localhost:5173`. It polls the FastAPI dashboard, recovery-plan, work-order, notification, analytics, and approval APIs every few seconds. FastAPI runs at `http://127.0.0.1:8000` and persists operational records in SQLite.

## 2. Automatic Scenario Initialization

On application load, the frontend checks for an active disruption. If none exists, it calls `POST /api/v1/demo/start`. The backend returns the Chennai storm disruption, impact result, three recovery plans, maintenance work order, notification preview, and pending approval state.

## 3. Disruption Detection Agent

Weather and runway-event inputs are received. The Detection Agent records the Chennai severe-weather event, classifies it as CRITICAL, stores the event, and assigns it a unique disruption ID.

## 4. Impact Analysis Agent

The Impact Agent correlates:

- 17 affected flights
- 650 affected passengers
- 46 affected crew
- 83 missed connections
- 20 VIP passengers
- Impact score of 92

The frontend displays these values across the Command Center and Impact Analysis dashboards.

## 5. Recovery Planning Agent

The Planning Agent generates three alternatives:

- Option A: divert and reaccommodate
- Option B: hold departures and use alternate runway capacity
- Option C: cancel low-load rotations and proactively rebook

Every plan includes cost, confidence, risk, operational impact, passenger impact, reasoning, and trade-offs.

## 6. Maintenance Agent

The Maintenance Agent identifies probable storm-debris and water-ingress root causes, recommends the Airport Electrical Duty Team, estimates a 75-minute repair window, and stores a work order. Maintenance buttons update the work order to IN_PROGRESS or COMPLETED.

## 7. Controller Approval

The controller selects an option or opens Controller Approvals. The frontend sends:

`POST /api/v1/approvals`

with the plan ID, decision (`approve`, `reject`, or `override`), and reason.

The backend:

1. Finds the selected plan.
2. Updates plan status to APPROVED, REJECTED, or OVERRIDDEN.
3. Creates or updates the approval record.
4. Writes a complete audit record.
5. Queues a passenger notification batch for approval.
6. Returns the decision and actor information.

The React UI refreshes plans and dashboard data, changes the card status, and displays success feedback in the header.

## 8. Notification Agent

Approved plans queue Email, SMS, and WhatsApp communications. Messages are multilingual, personalized when passenger preferences are available, and linked to the disruption and plan.

## 9. Dynamic Replanning

Clicking Trigger Replan sends a condition update. The Replanning Agent recalculates plan confidence and disruption status, stores replanning history, and writes an audit event. Runway reopening changes the disruption to MONITORING and makes the recovery options reflect the updated operating condition.

## 10. Traveler Self-Service

The Traveler Portal presents:

- Delay and flight status
- Rebooking choices
- Refund choices
- Alternative routes
- Personalized operational updates

## 11. Audit and Governance

Every approval, rejection, override, replanning event, condition update, work-order change, and notification is correlated through API responses, SQLite persistence, audit records, and the UI.

## Jury Talking Point

The platform is not an isolated dashboard. It is a human-governed operational decision system: detect the event, quantify impact, generate alternatives, require controller authorization, coordinate maintenance, communicate with travelers, and continuously recalculate as conditions change.
