from pydantic import BaseModel, Field


class InvestigationRequest(BaseModel):
    incident_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=3, max_length=2_000)
    service: str = Field(default="checkout", min_length=1, max_length=100)
    time_range_minutes: int = Field(default=30, ge=1, le=24 * 60)


class EvidenceItem(BaseModel):
    source: str
    detail: str
    observed_at: str | None = None


class InvestigationResponse(BaseModel):
    incident_id: str
    status: str
    root_cause: str
    confidence: float = Field(ge=0, le=1)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
