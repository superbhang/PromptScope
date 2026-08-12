# Architecture.md
# LLM Observatory - System Architecture

## Version
1.0

---

# 1. Architecture Overview

LLM Observatory is designed as an AI Operations Intelligence Platform. It sits between client applications and multiple LLM providers, capturing telemetry, storing analytics, evaluating quality, and generating AI-powered recommendations.

```text
                Client Application
                       │
                       ▼
                FastAPI API Gateway
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
   Request Logger   LiteLLM Router  Metrics Collector
        │              │
        ▼              ▼
    PostgreSQL   OpenAI/Gemini/Claude
        │
        ▼
 Analytics Engine
        │
 ┌──────┼──────────────┐
 ▼      ▼              ▼
Dashboard AI Advisor Quality Engine
```

---

# 2. Core Components

## API Gateway

Responsibilities:
- Accept all client requests
- Validate payloads
- Authenticate requests (future)
- Route requests to LiteLLM
- Measure latency
- Forward responses

Technology:
- FastAPI
- Pydantic

---

## LiteLLM Router

Responsibilities:
- Abstract provider APIs
- Route requests to OpenAI, Gemini, Claude
- Normalize responses
- Handle provider errors

---

## Request Logger

Every request generates a telemetry record.

Captured fields:
- Timestamp
- Provider
- Model
- Prompt
- Response
- Prompt Tokens
- Completion Tokens
- Total Tokens
- Cost
- Latency
- Endpoint
- Status

Stored in PostgreSQL.

---

## PostgreSQL

Acts as the primary data store.

Tables:
- requests
- providers
- models
- prompt_embeddings
- recommendations
- quality_scores
- anomaly_events

---

## Analytics Engine

Responsible for:
- Cost aggregation
- Latency aggregation
- Token aggregation
- Usage trends
- Provider comparison
- Endpoint statistics

Output is consumed by the dashboard.

---

## AI Advisor

Uses historical telemetry to generate recommendations.

Responsibilities:
- Cost optimization
- Prompt optimization
- Provider recommendations
- Token reduction
- Weekly summaries
- Root-cause explanations

Uses Gemini/OpenAI for reasoning.

---

## Prompt Intelligence

Pipeline:
1. Generate embeddings
2. Store embeddings
3. Compare semantic similarity
4. Detect duplicates
5. Cluster prompts

Technologies:
- sentence-transformers
- cosine similarity
- scikit-learn (DBSCAN/KMeans)

---

## Quality Engine

Evaluates model responses using another LLM.

Metrics:
- Hallucination
- Groundedness
- Helpfulness
- Faithfulness
- Toxicity

Results are stored for long-term analysis.

---

## Dashboard

Frontend built with React.

Pages:
- Home
- Analytics
- Requests
- Providers
- Recommendations
- Quality
- Settings

Widgets:
- KPI Cards
- Charts
- Tables
- Filters

---

# 3. Request Lifecycle

1. Client sends request.
2. FastAPI validates payload.
3. Logger creates request record.
4. LiteLLM forwards request.
5. Provider generates response.
6. Logger updates telemetry.
7. Analytics refresh.
8. AI Advisor consumes historical data.
9. Dashboard displays updated metrics.

---

# 4. Data Flow

```text
Client
  │
  ▼
Gateway
  │
  ▼
LiteLLM
  │
  ▼
LLM Provider
  │
  ▼
Response
  │
  ▼
Logger
  │
  ▼
PostgreSQL
  │
  ├── Analytics
  ├── AI Advisor
  ├── Quality Engine
  └── Dashboard
```

---

# 5. Folder Structure

```text
backend/
 ├── api/
 ├── analytics/
 ├── ai/
 ├── database/
 ├── models/
 ├── schemas/
 ├── services/
 ├── utils/
 └── main.py

frontend/
 ├── pages/
 ├── components/
 ├── charts/
 ├── hooks/
 └── services/
```

---

# 6. Design Principles

- Modular architecture
- Provider abstraction
- Clean Architecture
- SOLID principles
- Async I/O
- RESTful APIs
- Separation of concerns

---

# 7. Future Architecture

Future enhancements:
- Redis caching
- Celery workers
- Background jobs
- Kafka event streaming
- RBAC
- Multi-tenancy
- Kubernetes deployment
- Horizontal scaling
- AI Operations Copilot
- Automatic model routing

---

# 8. Deployment Architecture

```text
React
   │
   ▼
FastAPI
   │
   ├── PostgreSQL
   ├── LiteLLM
   ├── Prometheus
   └── Grafana
```

Docker Compose will orchestrate all services for local development.

---

# 9. Scalability Strategy

- Stateless API
- Database indexing
- Pagination
- Aggregation queries
- Horizontal API scaling
- Future Redis caching
- Background processing for AI analysis

---

# 10. Conclusion

The architecture is designed around a central gateway that captures every LLM interaction. By separating telemetry, analytics, AI reasoning, and visualization into independent modules, the platform remains maintainable, scalable, and extensible while providing complete operational visibility into production LLM systems.
