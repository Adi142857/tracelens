"""Small deterministic telemetry fixture used by the first TraceLens MVP."""

from datetime import datetime, timezone


def fetch_logs(service: str, time_range_minutes: int) -> list[dict[str, str]]:
    now = datetime.now(timezone.utc).isoformat()
    return [
        {"timestamp": now, "level": "ERROR", "service": service,
         "message": "database connection pool exhausted; acquire timeout after 3000ms"},
        {"timestamp": now, "level": "WARN", "service": service,
         "message": "retry attempt 2 for query get_cart_items"},
        {"timestamp": now, "level": "ERROR", "service": service,
         "message": "request failed with upstream database timeout"},
    ]


def fetch_metrics(service: str, time_range_minutes: int) -> dict[str, float | str]:
    return {
        "service": service,
        "window_minutes": float(time_range_minutes),
        "p95_latency_ms": 2_400.0,
        "baseline_p95_latency_ms": 280.0,
        "error_rate_percent": 8.4,
        "baseline_error_rate_percent": 0.5,
        "db_pool_utilization_percent": 100.0,
    }
