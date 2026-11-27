# Security Architecture

- JWT access tokens with role claims.
- Controller, maintenance, passenger, and admin roles.
- Mandatory approval for operational plans.
- Pydantic validation and HTTP status isolation.
- Audit entity, actor, action and immutable decision reason.
- CORS allow-list and correlation IDs.
- Secret values supplied through environment variables.
- Production requirements: TLS, key rotation, managed IAM, provider secret vault, database encryption and backup/restore testing.
