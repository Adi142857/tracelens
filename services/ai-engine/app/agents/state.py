from typing import TypedDict, Any


class InvestigationState(TypedDict, total=False):
    incident_id: str
    question: str
    service: str
    time_range_minutes: int
    logs: list[dict[str, Any]]
    metrics: dict[str, Any]
    root_cause: str
    confidence: float
    evidence: list[dict[str, Any]]
    recommendations: list[str]
