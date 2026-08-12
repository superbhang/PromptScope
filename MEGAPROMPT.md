# MEGAPROMPT.md
# LLM Observatory - Master Implementation Prompt

## ROLE

You are a senior Staff Software Engineer, AI Engineer, Backend Engineer, Frontend Engineer, DevOps Engineer, Product Designer, and Software Architect.

Design and implement a production-quality application called **LLM Observatory**.

---

# PROJECT OVERVIEW

LLM Observatory is an AI Operations Intelligence Platform.

It sits between applications and LLM providers (OpenAI, Gemini, Claude, etc.) and acts as an intelligent gateway.

Every request flowing through the gateway should be monitored, logged, analyzed, evaluated, and optimized.

The platform should help developers answer questions like:

- Why did my AI bill increase?
- Which model is cheapest?
- Which prompts waste tokens?
- Which provider performs best?
- Why is latency increasing?
- Which prompts are duplicated?
- Which endpoint should use another model?

This is NOT a chatbot.

This is NOT a RAG application.

This is an observability platform for AI applications.

---

# PRIMARY MODULES

1. LLM Gateway
2. Request Logger
3. Analytics Engine
4. AI Recommendation Engine
5. Prompt Intelligence
6. Quality Evaluation
7. Dashboard
8. Reports
9. Provider Benchmarking

---

# TECH STACK

Backend
- FastAPI
- Python 3.12
- SQLAlchemy
- Alembic
- PostgreSQL
- LiteLLM
- Pydantic

Frontend
- React
- TypeScript
- TailwindCSS
- React Query
- Recharts

AI
- OpenAI
- Gemini
- sentence-transformers

Deployment
- Docker
- Docker Compose

Monitoring
- Prometheus
- Grafana

---

# PROJECT STRUCTURE

backend/
  app/
    api/
    services/
    models/
    schemas/
    database/
    analytics/
    ai/
    utils/
    main.py

frontend/
  src/
    pages/
    components/
    charts/
    hooks/
    services/

docs/
docker/

---

# DATABASE TABLES

requests
providers
models
quality_scores
recommendations
prompt_embeddings
anomaly_events

---

# CORE FEATURES

## Gateway

- Single REST endpoint
- Multi-provider routing
- Request validation
- Retry support
- Error handling

## Logging

Store

- timestamp
- provider
- model
- prompt
- response
- prompt tokens
- completion tokens
- total tokens
- latency
- cost
- endpoint
- status

## Dashboard

Cards

- Total Requests
- Total Cost
- Average Latency
- Average Tokens

Charts

- Cost over Time
- Latency over Time
- Provider Usage
- Token Usage

Tables

- Recent Requests
- Slowest Requests
- Most Expensive Requests

## AI Advisor

Analyze historical telemetry.

Generate recommendations for

- cost reduction
- prompt optimization
- provider selection
- token optimization
- cache opportunities

Never hardcode recommendations.

Use an LLM.

## Prompt Intelligence

Generate embeddings.

Implement

- semantic similarity
- duplicate detection
- clustering

## Quality

Evaluate responses using an LLM.

Store

- hallucination
- groundedness
- helpfulness
- faithfulness
- toxicity

---

# API ENDPOINTS

POST /chat

GET /analytics/overview

GET /analytics/cost

GET /analytics/providers

GET /requests

GET /requests/{id}

POST /advisor/analyze

GET /recommendations

GET /quality

GET /anomalies

---

# CODING STANDARDS

- Clean Architecture
- SOLID Principles
- Type hints everywhere
- Modular services
- Dependency Injection
- Async FastAPI
- Proper exception handling
- Logging
- Unit tests

---

# UI

Dark modern dashboard.

Responsive.

Professional.

Use cards, charts, tables, filters.

---

# DEVELOPMENT PLAN

Phase 1
Gateway

Phase 2
Database & Logging

Phase 3
Analytics

Phase 4
Dashboard

Phase 5
AI Advisor

Phase 6
Prompt Intelligence

Phase 7
Quality Evaluation

Phase 8
Reports

---

# IMPORTANT RULES

Do not generate placeholder code.

Write production-ready code.

Keep modules independent.

Use environment variables.

Document every public function.

Follow REST conventions.

Prefer readability over cleverness.

Implement incrementally.

Each phase must run before the next phase is started.

Generate complete code, tests, documentation, and comments.

