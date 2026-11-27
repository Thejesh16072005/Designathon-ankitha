# User Stories and Definition of Ready

## Epics

### EPIC-D: Disruption Detection

- **US-D01:** As an operations controller, I want weather and runway events ingested automatically so that I can know about operational closures quickly.
- **US-D02:** As a controller, I want duplicate events consolidated so that I do not receive repeated alerts for one disruption.
- **US-D03:** As a duty manager, I want severity and confidence shown so that I can prioritize response.
- **US-D04:** As a rail controller, I want rail signal failures detected so that affected trains are identified.
- **US-D05:** As a maintenance manager, I want asset-health events classified so that critical failures receive immediate work orders.

### EPIC-I: Impact Analysis

- **US-I01:** As a controller, I want affected flights listed with timing and capacity impact.
- **US-I02:** As a crew scheduler, I want affected crew assignments identified with duty-risk context.
- **US-I03:** As passenger care, I want affected passengers and VIP counts listed with privacy controls.
- **US-I04:** As a controller, I want missed and at-risk connections highlighted.
- **US-I05:** As a duty manager, I want an explainable impact score and component breakdown.

### EPIC-P: Recovery Planning

- **US-P01:** As a controller, I want at least three recovery options for each qualifying disruption.
- **US-P02:** As a controller, I want cost, risk, passenger impact, operational impact, confidence, and trade-offs for each option.
- **US-P03:** As a controller, I want a recommended plan and clear reasons.
- **US-P04:** As a controller, I want revised options automatically after conditions change.
- **US-P05:** As an auditor, I want every plan version and source signal retained.

### EPIC-M: Maintenance

- **US-M01:** As a maintenance manager, I want probable root causes and evidence.
- **US-M02:** As a maintenance manager, I want a work order generated for an asset failure.
- **US-M03:** As a dispatcher, I want a qualified technician recommendation.
- **US-M04:** As a maintenance manager, I want an estimated repair window and status.

### EPIC-N: Notifications

- **US-N01:** As a passenger care agent, I want approved passenger communication sent through the preferred channel.
- **US-N02:** As a traveler, I want an update in English or Tamil.
- **US-N03:** As a passenger care agent, I want failed notifications visible and retryable.
- **US-N04:** As a privacy officer, I want channel consent and opt-out enforced.

### EPIC-C: Controller Workflow

- **US-C01:** As a controller, I want to approve a plan with a reason.
- **US-C02:** As a controller, I want to reject a plan with a reason.
- **US-C03:** As a controller, I want to override the recommendation while recording justification.
- **US-C04:** As an auditor, I want the complete identity and timestamp trail.
- **US-C05:** As a system, I want stale plans prevented from approval after material condition changes.

### EPIC-R: Replanning and Traveler Portal

- **US-R01:** As a controller, I want replanning triggered by runway reopening or capacity change.
- **US-R02:** As a traveler, I want current booking delay status and missed-connection warnings.
- **US-R03:** As a traveler, I want eligible rebooking options and alternative routes.
- **US-R04:** As a traveler, I want refund or waiver options where policy allows.
- **US-R05:** As a duty manager, I want a disruption timeline showing all decision revisions.

## Definition of Ready

A story is ready when:

- It has a unique ID and measurable acceptance criteria.
- Relevant personas, roles, privacy class, and risk level are identified.
- API/data dependencies and external fallbacks are known.
- The happy path and at least one failure path are specified.
- The audit event and correlation ID behavior are known.
- UI states include loading, empty, degraded, and error conditions.
- Security and personal-data handling are stated.

## Definition of Done

- Implementation satisfies acceptance criteria and published OpenAPI contract.
- Unit, integration, authorization, and relevant end-to-end tests pass.
- Structured logs and metrics include trace/correlation IDs.
- No secrets or mock credentials are committed.
- Accessibility and responsive behavior are validated.
- Audit and rollback behavior are demonstrable.
- Risks and unresolved decisions are recorded.
