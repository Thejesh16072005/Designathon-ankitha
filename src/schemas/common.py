from datetime import datetime
from pydantic import BaseModel, Field


class APIEnvelope(BaseModel):
    success: bool = True
    data: object
    correlation_id: str


class ApprovalRequest(BaseModel):
    plan_id: str
    decision: str = Field(pattern="^(approve|reject|override)$")
    reason: str = Field(min_length=3, max_length=1000)
    override_reason: str | None = None


class DisruptionInput(BaseModel):
    source: str
    category: str
    title: str
    description: str
    location: str
    severity_hint: str | None = None


class ReplanRequest(BaseModel):
    disruption_id: str
    condition: str
