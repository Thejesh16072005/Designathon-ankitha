# Chennai Storm Demo Script

## Setup

1. Start Docker Compose: `docker compose up --build`
2. Open `http://localhost:5173`
3. Open API docs at `http://localhost:8000/docs`

## Presentation Flow

1. Click **Start Chennai Demo**.
2. Show the critical disruption and live weather/asset feed.
3. Open Impact Analysis to show 17 flights, 650 travelers, 46 crew and 83 missed connections.
4. Open Recovery Planner and compare the three options.
5. Open Approvals and approve the divert/reaccommodate plan.
6. Open Maintenance to show RCA and the 75-minute work order.
7. Open Notifications to show multilingual delivery.
8. Trigger replan for `RUNWAY R1 REOPENED` and show updated confidence/history.

## Sample API Calls

`POST /api/v1/demo/start`

`POST /api/v1/approvals` with `{"plan_id":"PLAN-ID","decision":"approve","reason":"Approved after operational review"}`

`POST /api/v1/replan` with `{"disruption_id":"DSP-ID","condition":"RUNWAY R1 REOPENED"}`
