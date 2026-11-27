# User Personas

## P1 — Operations Controller, Priya Raman

- **Goals:** Restore capacity quickly; compare cost, passenger impact, risk, and crew constraints; provide an auditable decision.
- **Needs:** One live disruption view, three ranked plans, explainability, approvals, replan triggers, and rollback visibility.
- **Frictions:** Alert noise, conflicting plan estimates, limited time, and legacy handoffs.
- **Technical comfort:** High.
- **Permissions:** View disruption, create/approve/reject/override plans, initiate replanning.

## P2 — Maintenance Duty Manager, Arjun Menon

- **Goals:** Diagnose assets correctly and dispatch the right technician with an achievable repair window.
- **Needs:** Root-cause confidence, alarm history, work-order status, asset availability, and spare-part state.
- **Frictions:** Ambiguous failure data and overlapping maintenance windows.
- **Technical comfort:** Medium-high.
- **Permissions:** Create/update work orders and close maintenance actions.

## P3 — Passenger Care Agent, Meera Iyer

- **Goals:** Resolve traveler questions and trigger suitable rebooking/refund options.
- **Needs:** Passenger booking context, missed connections, preferences, mobility assistance, VIP status, and notification history.
- **Frictions:** Repeated calls, stale schedule information, and unavailable alternatives.
- **Technical comfort:** Medium.
- **Permissions:** View passengers and plans; request customer communications; cannot approve operations plans.

## P4 — Traveler, Rahul Kumar

- **Goals:** Understand delay, choose an acceptable option, and receive updates without calling support.
- **Needs:** Mobile-first status, connection risks, rebooking/refund choices, alternate routes, language preference, and inbound/outbound links.
- **Frictions:** Technical jargon, uncertainty, and duplicate messages.
- **Technical comfort:** Variable.
- **Permissions:** Anonymous or authenticated read-only access to their own bookings.

## P5 — Duty Manager / Executive, Kavitha Rao

- **Goals:** Understand network-level disruption, intervention health, and financial impact.
- **Needs:** Summary KPIs, escalations, SLA compliance, analytics, and complete audit.
- **Frictions:** Too much operational detail or late information.
- **Technical comfort:** Medium.
- **Permissions:** Read dashboards and export reports; approve high-impact exceptions if role policy allows.

## P6 — Platform Reliability Engineer, Daniel Thomas

- **Goals:** Keep workflows reliable and traceable.
- **Needs:** Structured logs, correlation IDs, agent retries, metrics, provider failure modes, and audit retrieval.
- **Frictions:** Non-deterministic AI, stale cache, and external service outages.
- **Technical comfort:** High.
- **Permissions:** Platform diagnostics and operational configuration; no passenger or controller approval execution.

## P7 — System Administrator/Security Officer

- **Goals:** Control identities and prevent unauthorized operational decisions.
- **Needs:** MFA-capable identity integration, least-privilege roles, secret management, audit export, and retention controls.
- **Frictions:** Shared accounts and overly broad role assignments.
- **Technical comfort:** High.
- **Permissions:** Identity, role, and security configuration; no automatic approval bypass.
