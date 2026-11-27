# HLD / LLD

## HLD

The platform separates API, workflow, domain, persistence and provider layers. Agents communicate through typed state in a LangGraph workflow. Immutable audit events are emitted for decisions and notifications.

## LLD

- API schemas validate all requests in Pydantic.
- Agent nodes update the shared typed workflow state.
- Recovery plans contain cost, risk, confidence and trade-offs.
- Approval endpoints enforce controller/admin roles.
- Demo state is deterministic and contains 100 flights, 5,000 passengers, 500 crew and 50 assets.

## Sequence

Event → detect → persist disruption → impact → plans → work order → approval request → approve/reject/override → notify → replan on condition change.
