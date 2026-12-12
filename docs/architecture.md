# TraceLens architecture

## Responsibilities

| Component | Responsibility |
|---|---|
| Cloudflare Worker | HTTP entry point and routing |
| Cloudflare Agent | Durable investigation/session state |
| FastAPI service | Validates requests and exposes the investigation API |
| LangGraph | Executes typed, observable investigation steps |
| Telemetry repository | Supplies logs and metrics (demo implementation today) |
| Analysis node | Produces cause, confidence, evidence and remediation suggestions |

## Investigation sequence

1. Client submits an incident ID, question, service and time window.
2. The Worker forwards the request to the Agent.
3. The Agent calls the authenticated Python endpoint.
4. LangGraph fetches logs and metrics in separate nodes.
5. The analysis node uses the configured chat model, or the deterministic fallback if no API key is present.
6. The API returns the structured report; the Agent updates durable state and returns the report to the caller.

## Trust boundaries

The Cloudflare-to-Python request is authenticated with a shared secret. The API does not expose secrets in responses. Telemetry is untrusted input and must be size-bounded and sanitized before being added to prompts. A production version should use service identity/OIDC or mTLS, tenant-aware authorization, persistent audit records, and secret rotation.

## Scaling path

The graph is deliberately kept independent of Cloudflare. It can later gain PostgreSQL checkpointers, pgvector retrieval, OpenTelemetry adapters, and asynchronous job execution without changing the API contract. Cloudflare Workflows can be introduced when investigations become long-running or need durable retries.
