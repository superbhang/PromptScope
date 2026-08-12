# Database.md
# LLM Observatory - Database Design

## Version
1.0

---

# Overview

PostgreSQL is the primary relational database used to store all telemetry, analytics, AI recommendations, quality evaluations, and system metadata.

Design goals:

- Normalize core entities
- Fast analytical queries
- Scalable request history
- Easy future expansion

---

# Entity Relationship

```text
Providers ─────┐
               │
Models ────────┤
               │
            Requests ─────────────┐
               │                  │
               │                  │
      Quality Scores      Prompt Embeddings
               │                  │
               └──────────┬───────┘
                          │
                 Recommendations
                          │
                    Anomaly Events
```

---

# Table: providers

Purpose: Stores supported LLM providers.

| Column | Type | Constraints |
|--------|------|-------------|
| id | UUID | PK |
| name | VARCHAR(50) | UNIQUE |
| base_url | TEXT | |
| active | BOOLEAN | DEFAULT TRUE |
| created_at | TIMESTAMP | |

Indexes:
- UNIQUE(name)

Sample:

```text
OpenAI
Gemini
Claude
DeepSeek
```

---

# Table: models

Purpose: Stores supported models.

| Column | Type |
|--------|------|
| id | UUID |
| provider_id | UUID FK providers.id |
| model_name | VARCHAR(100) |
| context_window | INTEGER |
| input_price | DECIMAL |
| output_price | DECIMAL |
| active | BOOLEAN |

Indexes

- provider_id
- model_name

---

# Table: requests

Purpose: Core telemetry table.

| Column | Type |
|--------|------|
| id | UUID |
| timestamp | TIMESTAMP |
| provider_id | UUID |
| model_id | UUID |
| endpoint | VARCHAR |
| prompt | TEXT |
| response | TEXT |
| prompt_tokens | INTEGER |
| completion_tokens | INTEGER |
| total_tokens | INTEGER |
| latency_ms | FLOAT |
| estimated_cost | DECIMAL |
| status | VARCHAR |
| error_message | TEXT |

Indexes

- timestamp
- provider_id
- model_id
- endpoint
- status
- latency_ms

---

# Table: prompt_embeddings

Purpose: Semantic similarity.

| Column | Type |
|--------|------|
| id | UUID |
| request_id | UUID |
| embedding_model | VARCHAR |
| vector | VECTOR |
| created_at | TIMESTAMP |

Relationship

request_id → requests.id

---

# Table: quality_scores

Purpose: LLM evaluation results.

| Column | Type |
|--------|------|
| id | UUID |
| request_id | UUID |
| hallucination | FLOAT |
| groundedness | FLOAT |
| helpfulness | FLOAT |
| faithfulness | FLOAT |
| toxicity | FLOAT |
| evaluated_at | TIMESTAMP |

---

# Table: recommendations

Purpose: AI generated suggestions.

| Column | Type |
|--------|------|
| id | UUID |
| title | VARCHAR |
| description | TEXT |
| category | VARCHAR |
| confidence | FLOAT |
| created_at | TIMESTAMP |
| resolved | BOOLEAN |

Categories:
- Cost
- Latency
- Quality
- Prompt
- Provider

---

# Table: anomaly_events

Purpose: Store detected anomalies.

| Column | Type |
|--------|------|
| id | UUID |
| event_time | TIMESTAMP |
| anomaly_type | VARCHAR |
| severity | VARCHAR |
| description | TEXT |
| request_id | UUID NULL |
| resolved | BOOLEAN |

---

# Relationships

providers (1) ------ (*) models

providers (1) ------ (*) requests

models (1) --------- (*) requests

requests (1) ------- (1) quality_scores

requests (1) ------- (1) prompt_embeddings

requests (1) ------- (*) anomaly_events

---

# Index Strategy

Create indexes on:

- timestamp
- provider_id
- model_id
- endpoint
- status
- latency_ms
- estimated_cost

These optimize dashboard filtering and analytics.

---

# Sample Request Record

```json
{
  "provider":"OpenAI",
  "model":"gpt-4.1-mini",
  "prompt_tokens":420,
  "completion_tokens":188,
  "total_tokens":608,
  "latency_ms":1450,
  "estimated_cost":0.018,
  "status":"SUCCESS"
}
```

---

# Example Queries

## Daily Cost

```sql
SELECT DATE(timestamp),
SUM(estimated_cost)
FROM requests
GROUP BY DATE(timestamp);
```

## Average Latency

```sql
SELECT AVG(latency_ms)
FROM requests;
```

## Most Used Provider

```sql
SELECT provider_id,
COUNT(*)
FROM requests
GROUP BY provider_id
ORDER BY COUNT(*) DESC;
```

## Most Expensive Endpoint

```sql
SELECT endpoint,
SUM(estimated_cost)
FROM requests
GROUP BY endpoint
ORDER BY SUM(estimated_cost) DESC;
```

---

# Migration Strategy

Use Alembic for schema migrations.

Rules:

- Never modify production tables manually.
- Every schema change must have a migration.
- Keep migrations reversible.

---

# Future Tables

- users
- api_keys
- teams
- budgets
- alerts
- report_history
- prompt_versions
- deployments
- provider_health

---

# Conclusion

The schema is centered around the requests table, which acts as the source of truth for all telemetry. Every analytics dashboard, AI recommendation, quality score, and anomaly originates from request data, making the design simple, extensible, and optimized for operational intelligence.
