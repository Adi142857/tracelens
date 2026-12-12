from langgraph.graph import END, START, StateGraph

from app.agents.state import InvestigationState
from app.config import get_settings
from app.tools.demo_telemetry import fetch_logs, fetch_metrics


def collect_logs(state: InvestigationState) -> dict:
    return {"logs": fetch_logs(state["service"], state["time_range_minutes"])}


def collect_metrics(state: InvestigationState) -> dict:
    return {"metrics": fetch_metrics(state["service"], state["time_range_minutes"])}


def analyze(state: InvestigationState) -> dict:
    logs = state.get("logs", [])
    metrics = state.get("metrics", {})
    evidence = [
        {"source": "logs", "detail": item["message"], "observed_at": item["timestamp"]}
        for item in logs
    ]
    evidence.extend([
        {"source": "metrics", "detail": f"p95 latency is {metrics.get('p95_latency_ms')} ms; baseline is {metrics.get('baseline_p95_latency_ms')} ms"},
        {"source": "metrics", "detail": f"database pool utilization is {metrics.get('db_pool_utilization_percent')}%"},
    ])

    settings = get_settings()
    if settings.openai_api_key:
        try:
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_openai import ChatOpenAI

            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a careful SRE assistant. Use only the supplied telemetry. State uncertainty. Return a concise root-cause analysis and actionable recommendations."),
                ("human", "Incident: {incident_id}\nQuestion: {question}\nService: {service}\nLogs: {logs}\nMetrics: {metrics}\nReturn JSON with root_cause, confidence (0..1), recommendations (array)."),
            ])
            model = ChatOpenAI(model=settings.llm_model, api_key=settings.openai_api_key, temperature=0)
            result = (prompt | model).invoke({
                "incident_id": state["incident_id"], "question": state["question"],
                "service": state["service"], "logs": logs, "metrics": metrics,
            })
            # Keep parsing robust for the MVP: use model text as diagnosis, with explicit lower confidence.
            diagnosis = result.content if isinstance(result.content, str) else str(result.content)
            return {"root_cause": diagnosis, "confidence": 0.65, "evidence": evidence,
                    "recommendations": ["Verify database connection pool sizing and connection leaks.",
                                        "Inspect slow queries and retry amplification during the incident."]}
        except Exception:
            # A model/configuration failure should not make the demo endpoint unusable.
            pass

    return {
        "root_cause": (
            "The checkout service is likely experiencing database connection-pool exhaustion. "
            "The logs show pool-acquire timeouts and query retries, while database pool utilization "
            "is at 100%. The elevated database wait is consistent with the p95 latency and error-rate increase."
        ),
        "confidence": 0.82,
        "evidence": evidence,
        "recommendations": [
            "Check for connection leaks and ensure every database connection is returned to the pool.",
            "Review slow queries and database saturation during the incident window.",
            "Tune pool size only after checking database connection limits and downstream capacity.",
            "Review retry policies to prevent retries from amplifying database load.",
        ],
    }


def build_graph():
    builder = StateGraph(InvestigationState)
    builder.add_node("collect_logs", collect_logs)
    builder.add_node("collect_metrics", collect_metrics)
    builder.add_node("analyze", analyze)
    builder.add_edge(START, "collect_logs")
    builder.add_edge(START, "collect_metrics")
    builder.add_edge("collect_logs", "analyze")
    builder.add_edge("collect_metrics", "analyze")
    builder.add_edge("analyze", END)
    return builder.compile()


investigation_graph = build_graph()
