# TraceLens

### AI-Powered Observability & Incident Investigation

TraceLens is an AI-assisted observability platform that investigates backend incidents by analyzing logs and metrics, identifying potential root causes, and generating evidence-backed recommendations.

It combines **LangGraph-powered investigation workflows**, a **Python FastAPI AI engine**, and **Cloudflare Agents** to create a structured and extensible incident investigation system.

> **Project status:** MVP. The current implementation uses deterministic sample telemetry and supports LLM-based analysis when configured. Production observability integrations are part of the roadmap.

## The Problem

When a backend service experiences increased latency, elevated error rates, or unexpected failures, engineers often need to manually correlate logs, metrics, and other signals across multiple systems.

TraceLens explores how AI agents can simplify this process by turning an incident question into a structured investigation.

## Key Features

- **Natural-language investigations:** Ask questions about backend incidents.
- **Log analysis:** Collect and inspect relevant log evidence.
- **Metrics analysis:** Retrieve metrics associated with an incident.
- **Graph-based orchestration:** Use LangGraph to coordinate investigation steps.
- **AI-powered diagnosis:** Generate findings using an LLM, with a deterministic fallback.
- **Evidence-backed reports:** Present findings and recommended follow-up actions.
- **Durable agent sessions:** Use Cloudflare Agents and Durable Objects for application-level state.

## Architecture

```text
                    Client
                      |
                      v
          Cloudflare Worker + Agent
                  TypeScript
                      |
              Authenticated HTTP
                      |
                      v
               Python FastAPI
                      |
                      v
           LangGraph Investigation
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
       Fetch Logs  Fetch Metrics  Analyze
          |           |           |
          +-----------+-----------+
                      |
                      v
              Build Investigation
                    Report
                      |
                      v
           Diagnosis + Evidence
              + Recommendations
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| Cloudflare Workers | Application-facing API |
| Cloudflare Agents | Durable agent sessions and state |
| FastAPI | Python AI engine API |
| LangGraph | Investigation orchestration |
| LangChain | LLM and tool integration |
| Investigation tools | Log and metric retrieval |

The Cloudflare layer manages the application-facing agent experience, while Python owns the investigation logic. This separation allows the AI workflow to be developed and tested independently.

## Investigation Workflow

1. **Incident intake:** Receive an incident ID, service name, investigation question, and time range.
2. **Evidence collection:** Retrieve relevant logs and metrics.
3. **Analysis:** Evaluate the collected evidence using an LLM or deterministic fallback.
4. **Report generation:** Return a structured diagnosis with supporting evidence and recommendations.

### Example Investigation

**Question:**

"Why did checkout latency spike?"

**Investigation inputs:**

- Incident ID: `INC-1001`
- Service: `checkout`
- Time window: 30 minutes

The investigation workflow collects sample telemetry, analyzes the available signals, and returns a structured result.

## Tech Stack

| Category | Technology |
|---|---|
| Language | Python, TypeScript |
| AI orchestration | LangGraph, LangChain |
| Backend API | FastAPI |
| Agent runtime | Cloudflare Agents SDK |
| Durable state | Cloudflare Durable Objects |
| Development | Uvicorn, Wrangler |

## Project Structure

```text
tracelens/
├── services/
│   ├── ai-engine/
│   │   ├── app/
│   │   ├── .env.example
│   │   └── requirements.txt
│   │
│   └── cloudflare-agent/
│       └── wrangler.jsonc
│
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+
- npm
- Cloudflare account for Agent development
- OpenAI API key (optional)

### 1. Run the Python AI Engine

```bash
cd services/ai-engine

python -m venv .venv
source .venv/bin/activate

# Windows:
# .venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

API documentation:

`http://localhost:8000/docs`

Configure `OPENAI_API_KEY` in `.env` to enable LLM-based analysis. Without it, the deterministic fallback is used.

### 2. Run the Cloudflare Agent

Open another terminal:

```bash
cd services/cloudflare-agent

npm install
npx wrangler dev
```

Configure the following environment variables:

- `AI_ENGINE_URL`
- `AI_ENGINE_SECRET`

For local development, use Wrangler's `.dev.vars` configuration. Ensure the Worker can reach the Python service.

For deployment, host the Python service behind HTTPS before deploying the Cloudflare Worker.

## API Usage

**Endpoint**

`POST /api/v1/investigations`

Example request:

```json
{
  "incident_id": "INC-1001",
  "question": "Why did checkout latency spike?",
  "service": "checkout",
  "time_range_minutes": 30
}
```

The Cloudflare Worker exposes the application-facing route:

`/api/investigations`

## Testing

```bash
cd services/ai-engine

pip install -r requirements-dev.txt
pytest
```

## Roadmap

- [ ] Integrate real telemetry using OpenTelemetry.
- [ ] Add adapters for observability platforms.
- [ ] Persist incidents and investigation history in PostgreSQL.
- [ ] Implement pgvector-based retrieval for runbooks and historical incidents.
- [ ] Add real-time investigation updates using WebSockets.
- [ ] Build a Next.js investigation dashboard.
- [ ] Introduce multi-agent investigation and parallel tool execution.
- [ ] Add authentication, tenant isolation, and rate limiting.
- [ ] Implement CI/CD and production deployment.

## Security

- Never commit API keys, `.env`, or `.dev.vars` files.
- Use HTTPS for deployed service-to-service communication.
- Protect the Python engine with a strong internal authentication mechanism.
- Treat logs and external telemetry as untrusted input when passing them to an LLM.

---

**TraceLens** — From incident signals to evidence-backed investigations.
