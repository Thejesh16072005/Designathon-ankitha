# Non-Functional Requirements

- Availability: 99.9% target for control-plane operations.
- Detection-to-record: ≤10 seconds for high-severity events.
- Impact analysis: ≤60 seconds for demo scale.
- Replan visibility: ≤5 seconds.
- Security: JWT, RBAC, TLS termination, secrets and audit.
- Scalability: horizontally scalable stateless API; Redis-backed coordination.
- Resilience: provider retries, circuit breakers and deterministic demo fallback.
- Explainability: every plan includes reasoning, trade-offs and confidence.
- Observability: correlation IDs, latency, agent logs and structured errors.
- Accessibility: keyboard, responsive and readable operational UI.
