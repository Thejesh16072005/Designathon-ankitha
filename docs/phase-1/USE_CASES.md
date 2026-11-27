# Use Cases

## UC-01: Detect Chennai Runway Closure

**Primary actor:** Weather/Airport Operations Feed Adapter  
**Supporting actors:** Disruption Detection Agent, Operations Controller  
**Preconditions:** Airport, runway R1, weather feed, and authentication context exist.  
**Trigger:** Severe storm event and runway closure are ingested within the same operational window.

**Main flow:**

1. Adapter validates and persists raw weather event.
2. Closure event is normalized and submitted to the detection workflow.
3. Detection agent classifies event severity as critical and identifies runway R1.
4. System deduplicates against existing active closure for R1.
5. It creates a disruption with lifecycle status `DETECTED` and an impact correlation ID.
6. Impact workflow is queued automatically.
7. Controller is notified in the command center.

**Postconditions:** Active disruption and immutable detection audit entry exist.

**Exceptions:** Invalid event => 422 and no disruption; provider unavailable => feed retry; duplicate event => existing disruption remains authoritative.

## UC-02: Analyze Cascading Impact

**Primary actor:** Impact Analysis Agent  
**Preconditions:** Active disruption and operational snapshots exist.

**Flow:**

1. Query flights assigned to R1 or arriving/departing inside the closure window.
2. Resolve passengers and crew from active bookings and assignments.
3. Identify missed and at-risk connections using schedule and minimum-transfer buffers.
4. Aggregate VIP and special-assistance counts.
5. Calculate impact score and component breakdown.
6. Persist analysis version and audit trace.

**Exceptions:** Snapshot stale => mark low confidence and include caveat; missing crew assignment => partial-analysis status; no affected entities => return zero impact with explanation.

## UC-03: Generate Recovery Plan Set

**Primary actor:** Recovery Planning Agent  
**Preconditions:** Impact analysis completed.

**Flow:**

1. Generate options for holding/diverting, schedule retiming, and alternate capacity.
2. Calculate cost, passenger and crew impact, risk, confidence, and assumptions.
3. Rank options using policy weights.
4. Mark one option recommended.
5. Return at least three distinct options with trade-offs and human-readable reasoning.
6. Persist plan set and create controller approval request.

**Exceptions:** AI unavailable => deterministic plans; planning policy failure => no recommendation and manual escalation; stale impact => replan automatically.

## UC-04: Diagnose Asset and Create Work Order

**Primary actor:** Maintenance Agent  
**Preconditions:** Asset-health event exists for a relevant asset.

**Flow:**

1. Correlate health samples and prior maintenance history.
2. Rank probable root causes with evidence and confidence.
3. Identify required skills and available technicians.
4. Estimate repair window and downtime.
5. Create draft or approved work order according to maintenance policy.
6. Link work order to disruption and audit trail.

**Exceptions:** Insufficient evidence => low confidence and inspection task; no technician => escalation; stale asset state => flag revalidation.

## UC-05: Controller Approve, Reject, or Override

**Primary actor:** Operations Controller  
**Preconditions:** `PENDING_APPROVAL` request and current plan version exist.

**Approved flow:**

1. Controller reviews impact and plan set.
2. Controller approves option, enters reason, and confirms affected scope.
3. Workflow atomically changes plan status and approval state.
4. Notification and execution tasks are queued.
5. Audit entry records identity, role, before/after state, and reason.

**Rejected flow:** System records rejection reason and suspends execution.

**Override flow:** Controller selects non-recommended option and supplies mandatory justification. The selected plan is marked override and audited.

**Exceptions:** State changed concurrently => 409 Conflict; material replanning occurred => stale approval invalidated.

## UC-06: Notify Travelers

**Primary actor:** Notification Agent  
**Preconditions:** Plan approved and passenger notification policy allows channel.

**Flow:**

1. Resolve each passenger's preferred language and channels.
2. Render a personalized, minimal-data message.
3. Create idempotent notification records.
4. Dispatch through Email/SMS/WhatsApp adapters.
5. Update delivery status and retries.
6. Record channel outcome and correlation IDs.

**Exceptions:** Provider failure => retry; invalid address => fail with reason; no consent => do not send; duplicate trigger => idempotent no-op.

## UC-07: Dynamic Replanning

**Primary actor:** Replanning Agent  
**Trigger:** Runway reopen time, weather severity, capacity, schedule, inventory, or asset state changes.

**Flow:**

1. Validate and persist condition change.
2. Link it to disruption history.
3. Cancel stale pending approval if policy requires.
4. Re-run impact and planning agents.
5. Generate plan revision with superseded and changed fields.
6. Create a new approval request and notify controller.

**Postconditions:** Active plan set has version and change reason; controller sees supersession.

## UC-08: Traveler Self-Service

**Primary actor:** Traveler  
**Preconditions:** Authenticated booking or secure booking token.

**Flow:**

1. Retrieve own booking and disruption status.
2. View delay, missed connection, rebooking, refund, and route options.
3. Select an option when eligibility and approval policy permit.
4. Receive confirmation or support escalation.

**Exceptions:** Unauthorized booking access => 403/404 privacy-safe response; stale options => refresh; no eligibility => explain why.
