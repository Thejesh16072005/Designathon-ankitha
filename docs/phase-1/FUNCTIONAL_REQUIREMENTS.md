# Functional and Non-Functional Requirements

## Functional Requirements

| ID | Capability | Requirement | Priority | Acceptance Evidence |
|---|---|---|---|---|
| FR-DET-001 | Event ingestion | The system shall accept weather, runway, rail-signal, asset-health, and engine-failure events through typed APIs and feed adapters. | Must | Valid/invalid event API tests |
| FR-DET-002 | Disruption creation | It shall create a disruption with source, location, event window, severity, status, and correlation ID. | Must | Seeded Chennai storm response |
| FR-DET-003 | Deduplication | It shall correlate repeated events for the same resource and operational window without creating duplicate active disruptions. | Must | Duplicate event test |
| FR-DET-004 | Severity | It shall classify disruptions as informational, low, medium, high, or critical using configurable policy. | Must | Boundary severity tests |
| FR-IMP-001 | Affected flight discovery | It shall identify flights impacted by location, route, scheduled time, runway, gate, and status. | Must | Storm scenario API response |
| FR-IMP-002 | Affected train discovery | It shall identify trains impacted by route, station, line, and signal state. | Should | Rail signal scenario |
| FR-IMP-003 | Passenger discovery | It shall identify affected passengers through confirmed and active booking links. | Must | Passenger count and booking list |
| FR-IMP-004 | Crew discovery | It shall identify affected crew assignments and duty constraints. | Must | Crew count and assignments |
| FR-IMP-005 | Missed connections | It shall calculate missed and at-risk connections based on buffers and schedule updates. | Must | Deterministic connection calculation |
| FR-IMP-006 | VIP identification | It shall mark and aggregate VIP passengers while restricting unnecessary exposure. | Must | Masked VIP view |
| FR-IMP-007 | Impact score | It shall calculate an auditable 0–100 impact score with component breakdown. | Must | Score component output |
| FR-PLAN-001 | Option generation | It shall generate at least three recovery options for a disruption meeting planning policy. | Must | Three distinct plan IDs |
| FR-PLAN-002 | Plan economics | Every option shall include estimated direct cost, currency, confidence, operational impact, passenger impact, and risk. | Must | Plan schema validation |
| FR-PLAN-003 | Explanation | Every option shall include reasoning, trade-offs, assumptions, and human-readable summary. | Must | UI/API explanation fields |
| FR-PLAN-004 | Ranking | It shall rank plans by configurable policy and identify the recommended option. | Must | Ranking trace |
| FR-PLAN-005 | Plan revision | It shall preserve superseded plan versions and maintain replanning history. | Must | Versioned plans |
| FR-MAIN-001 | Asset diagnosis | It shall correlate asset health events and fault evidence into a diagnosis. | Must | Asset diagnosis response |
| FR-MAIN-002 | RCA | It shall provide probable root-cause candidates and confidence. | Must | Root-cause breakdown |
| FR-MAIN-003 | Work order | It shall create a work order with asset, fault, priority, technician, window, and status. | Must | Storm work-order record |
| FR-MAIN-004 | Technician recommendation | It shall recommend technicians based on skills, location, load, and availability. | Should | Technician explanation |
| FR-NOT-001 | Channels | It shall support Email, SMS, and WhatsApp notification requests and status tracking. | Must | Notification records |
| FR-NOT-002 | Personalization | Messages shall use passenger name, itinerary, delay, option, language, and booking reference as available. | Must | Template render tests |
| FR-NOT-003 | Multilingual | It shall support at least English and Tamil, with extensible language templates. | Must | Tamil and English output |
| FR-NOT-004 | Consent | It shall honor channel preference and suppress invalid or withdrawn channels. | Must | Consent tests |
| FR-CTL-001 | Approval | A controller shall approve a selected plan and provide an approval reason. | Must | State-transition tests |
| FR-CTL-002 | Reject | A controller shall reject a selected plan and require a rejection reason. | Must | State-transition tests |
| FR-CTL-003 | Override | A controller shall select a non-recommended plan and require justification and identity. | Must | Override audit record |
| FR-CTL-004 | Audit | It shall produce immutable audit entries for detection, analysis, planning, approval, notification, and replanning actions. | Must | Audit export/list API |
| FR-RPL-001 | Replanning trigger | It shall replans when runway capacity, weather, asset, schedule, or inventory conditions materially change. | Must | Replanning scenario |
| FR-RPL-002 | History | It shall retain disruption, impact, plan, approval, and condition-history lineage. | Must | Timeline view |
| FR-RPL-003 | Concurrency | It shall prevent stale plans from executing against changed conditions. | Must | Optimistic state test |
| FR-TVL-001 | Delay status | Travelers shall view delay and disruption status for their own booking. | Must | Traveler API/UI test |
| FR-TVL-002 | Rebooking/refund | Travelers shall view eligible rebooking and refund options. | Must | Eligibility tests |
| FR-TVL-003 | Alternate routes | The portal shall display alternative routes and impact labels. | Should | UI scenario |
| FR-AI-001 | AI fallback | AI failures shall fall back to deterministic policy-generated plans, never silently exposing the failure as success. | Must | Provider outage test |
| FR-AI-002 | Explainability | AI and policy recommendations shall expose source signals and limitations. | Must | Response model validation |
| FR-SEC-001 | Authentication | APIs shall require JWT bearer authentication except explicitly public traveler endpoints. | Must | Authentication tests |
| FR-SEC-002 | RBAC | Roles shall limit operations, maintenance, passenger-care, traveler, and admin actions. | Must | Authorization matrix tests |

## Non-Functional Requirements

| ID | Category | Requirement | Target |
|---|---|---|---|
| NFR-PERF-001 | Detection latency | 95th percentile event-to-disruption latency | <= 10 seconds |
| NFR-PERF-002 | Impact latency | 95th percentile impact analysis with demo volume | <= 60 seconds |
| NFR-PERF-003 | Planning latency | 95th percentile plan set generation | <= 45 seconds in AI mode, <= 5 seconds deterministic |
| NFR-PERF-004 | API response | Typical read APIs | <= 500 ms at P95 excluding provider calls |
| NFR-SCAL-001 | Demo scale | 100 flights, 5,000 passengers, 500 crew, 50 assets | Concurrent dashboard usage by 50 users |
| NFR-SCAL-002 | Horizontal scaling | Stateless FastAPI instances; shared Redis/PostgreSQL | Zero local process state |
| NFR-AVAIL-001 | Availability | Demo environment | >= 99.5% monthly |
| NFR-AVAIL-002 | Replanning queue | Queue-processing failures | Retry with exponential backoff and dead-letter state |
| NFR-SEC-001 | Secrets | No credentials in source or Docker Compose defaults | Secret provider/environment only |
| NFR-SEC-002 | Encryption | TLS in transit; PostgreSQL encrypted storage in production | Verified deployment policy |
| NFR-SEC-003 | Privacy | Role-aware masking of phone, email, and VIP information | Access-control tests |
| NFR-SEC-004 | Input validation | Pydantic schemas and parameter limits | Invalid-input rejection |
| NFR-REL-001 | Idempotency | Event and notification operations | Business idempotency key |
| NFR-REL-002 | Agent retries | Transient model/provider failure | 3 attempts with capped exponential backoff |
| NFR-REL-003 | Audit durability | Audit entries | Transactional or append-only sink; no silent loss |
| NFR-DATA-001 | Retention | Disruption history and audit metadata | Configurable; default 7 years for audit logs |
| NFR-DATA-002 | Time | UTC stored timestamps; local-time display | ISO 8601 and timezone-aware fields |
| NFR-MAIN-001 | Observability | Correlation IDs, logs, metrics, traces | Per API and workflow operation |
| NFR-MAIN-002 | Configuration | Environment-specific settings | Pydantic settings |
| NFR-USA-001 | Accessibility | Frontend WCAG 2.1 AA target | Keyboard and contrast validation |
| NFR-USA-002 | Responsiveness | Desktop and mobile layouts | 1440 px and 390 px acceptance |
| NFR-UX-001 | Demo mode | Core scenario runs without external AI credentials | Deterministic seeded data |

## Data Quality and Operational Policies

- Stored timestamps are timezone-aware UTC values.
- Monetary values use integer minor units or Decimal and an explicit currency code.
- Impact and confidence scores are normalized to 0–100 or 0–1 consistently with API documentation.
- VIP names are hidden in broad dashboards and disclosed only to authorized roles.
- Agent output must not execute side effects directly; side effects occur through domain services and approval gates.
