import hmac

from fastapi import Depends, FastAPI, Header, HTTPException

from app.agents.graph import investigation_graph
from app.config import get_settings
from app.schemas import EvidenceItem, InvestigationRequest, InvestigationResponse

app = FastAPI(title="TraceLens AI Engine", version="0.1.0")


def verify_internal_secret(x_internal_secret: str | None = Header(default=None)) -> None:
    expected = get_settings().ai_engine_secret
    if not x_internal_secret or not hmac.compare_digest(x_internal_secret, expected):
        raise HTTPException(status_code=401, detail="Invalid internal service credentials")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "tracelens-ai-engine"}


@app.post("/api/v1/investigations", response_model=InvestigationResponse,
          dependencies=[Depends(verify_internal_secret)])
def create_investigation(request: InvestigationRequest) -> InvestigationResponse:
    state = investigation_graph.invoke({
        "incident_id": request.incident_id,
        "question": request.question,
        "service": request.service,
        "time_range_minutes": request.time_range_minutes,
    })
    return InvestigationResponse(
        incident_id=request.incident_id,
        status="completed",
        root_cause=state["root_cause"],
        confidence=state["confidence"],
        evidence=[EvidenceItem(**item) for item in state["evidence"]],
        recommendations=state["recommendations"],
    )
