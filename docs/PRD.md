# Memora Product Requirements Document

**Version:** 0.1  
**Status:** MVP specification  
**Product:** Memora  
**Positioning:** Memory governance for AI agents

## 1. Product summary

Memora is an independent governance and observability layer for persistent AI memory. It connects to an existing memory store, identifies stale, duplicate, contradictory, superseded, expired, and policy-violating memories, recommends resolutions, and applies only approved changes while preserving provenance and audit history.

Memora is not a replacement memory database. The MVP operates beside existing stores.

## 2. Core problem

Persistent agents accumulate user preferences, customer facts, project statuses, prior decisions, summaries, inferred traits, and operational instructions. Over time these records develop defects:

- direct contradictions;
- older facts remaining active after replacement;
- semantic duplicates increasing retrieval noise and token cost;
- temporary facts remaining active after expiration;
- low-confidence inferences treated as facts;
- apparent conflicts caused by differing scope or time;
- incomplete deletion across summaries, embeddings, and derivative records;
- inconsistent facts across agents and stores.

The product must distinguish a true contradiction from a temporal change, scope difference, compatible fact, or historical event.

## 3. Product principles

1. Preserve history while changing active truth.
2. Require human approval for state-changing actions in the MVP.
3. Apply deterministic rules before LLM reasoning.
4. Make every recommendation explainable and traceable.
5. Treat time, scope, provenance, and source authority as first-class data.
6. Keep source events immutable.
7. Use provider-neutral adapters.
8. Optimize precision before recall.

## 4. MVP goals

The MVP must:

1. Import memories from JSON, CSV, REST, and PostgreSQL.
2. Store immutable source records and governed canonical records separately.
3. Normalize unstructured memory into structured claims.
4. Generate embeddings and retrieve likely related candidates without all-pairs comparison.
5. Classify relationships between memories.
6. Apply deterministic policies to recommend resolutions.
7. Present findings in a human review queue.
8. Apply approved resolutions transactionally.
9. Maintain an immutable audit trail.
10. Support dry-run scans.
11. Compare retrieval results before and after a proposed resolution.
12. Expose core behavior through REST APIs.
13. Run locally with Docker Compose.

## 5. Non-goals

The MVP will not:

- replace an agent-memory framework or vector database;
- automatically hard-delete memories;
- clean consumer ChatGPT memory;
- guarantee regulatory compliance;
- build a knowledge graph;
- provide a production-grade Next.js interface;
- support every model or memory provider;
- perform real-time inline governance for every agent request.

## 6. Target users

### AI application engineer

Needs to identify defective memory, understand recommendations, test resolutions, integrate via API, and avoid provider lock-in.

### AI platform lead

Needs cross-application memory quality, policies, auditability, ownership, and reduced production failures.

### Risk or compliance reviewer

Needs provenance, retention controls, sensitive-data review, deletion evidence, and audit exports.

## 7. Primary workflow

1. Create workspace.
2. Import memory records.
3. Normalize each memory into a structured claim.
4. Generate embeddings.
5. Start a scan.
6. Generate candidate memory pairs.
7. Apply deterministic rules.
8. Use an LLM for ambiguous semantic cases.
9. Evaluate policies.
10. Create review items.
11. Review evidence, confidence, time, scope, and recommendation.
12. Approve, change, reject, or dismiss the recommendation.
13. Apply approved resolution to canonical state.
14. Write immutable audit events.
15. Compare retrieval before and after the resolution.
16. Optionally create a reusable policy from the decision.

## 8. Relationship types

The classifier must support:

- `UNRELATED`
- `SUPPORTS`
- `DUPLICATE`
- `CONTRADICTS`
- `SUPERSEDES`
- `PARTIALLY_OVERLAPS`
- `SAME_FACT_DIFFERENT_SCOPE`
- `SAME_FACT_DIFFERENT_TIME`

## 9. Resolution actions

- `KEEP_BOTH`: preserve both active memories, optionally linked as scoped or temporal variants.
- `MERGE`: create a new canonical memory and mark source memories consolidated.
- `SUPERSEDE`: deactivate the older or less authoritative memory and link it to its replacement.
- `EXPIRE`: deactivate based on time or policy.
- `QUARANTINE`: exclude from normal retrieval while retaining for review.
- `DELETE`: soft-delete only in the MVP and require explicit approval.

Every resolution must be transactional, audited, idempotent, and reversible through a compensating action.

## 10. Structured claim

```json
{
  "subject": "Brian",
  "predicate": "prefers_response_style",
  "object": ["blunt", "high-density", "no-filler"],
  "scope": "assistant_responses",
  "valid_from": "2026-07-01T00:00:00Z",
  "valid_until": null,
  "certainty": 0.98,
  "is_explicit": true,
  "qualifiers": {},
  "source_quote": "Brian prefers blunt, high-density answers without filler."
}
```

Normalization must use validated structured output, preserve a supporting source quote, store model and prompt versions, allow manual correction, and retain claim history.

## 11. Core data model

### Workspace

`id`, `name`, timestamps.

### ImportBatch

Workspace, source type/name, status, record counts, metadata, timestamps.

### SourceMemory

Immutable imported evidence: workspace, subject, original content, source system, source record ID, source timestamp, raw payload, content hash.

### CanonicalMemory

Current governed state: workspace, subject, content, type, status, confidence, importance, validity interval, sensitivity, metadata, timestamps.

### MemorySourceLink

Links canonical memories to one or more source memories and records the relationship.

### ClaimVersion

Canonical memory, version, subject, predicate, object, scope, validity, certainty, explicit/inferred flag, qualifiers, source quote, model, prompt version.

### MemoryEmbedding

Canonical memory, claim version, provider, model, dimensions, vector, timestamp.

### MemoryRelationship

Workspace, memory A/B, relationship type, confidence, explanation, classifier type/version, status.

### Policy

Workspace, name, version, enabled flag, priority, match definition, action definition, timestamps.

### ReviewItem

Workspace, relationship, policy, proposed action/target, confidence, explanation, status, assignment, resolution link.

### Resolution

Workspace, review item, action, targets, resulting memory, reason, actor, applied/reversed timestamps.

### AuditEvent

Append-only event with workspace, entity, type, actor, reason, previous/resulting state, metadata, timestamp.

### Scan

Workspace, scan type/status, scope/configuration, progress counts, timings.

## 12. Candidate generation

Candidate generation must avoid quadratic comparison and prioritize:

1. same workspace;
2. same subject;
3. same predicate;
4. compatible scope;
5. overlapping validity periods;
6. vector similarity.

Initial defaults:

- similarity threshold: `0.72`;
- maximum candidates per memory: `20`;
- exact subject and predicate boosts enabled.

## 13. Classification pipeline

1. Exact hashes and source-record checks.
2. Deterministic domain rules.
3. Temporal and scope checks.
4. LLM classification for ambiguous cases.
5. Confidence thresholding.
6. Policy evaluation.

Required decision shape:

```json
{
  "relationship": "SUPERSEDES",
  "confidence": 0.91,
  "explanation": "The newer explicit preference replaces the older preference in the same scope.",
  "evidence": [{"memory_id": "uuid", "quote": "source text"}],
  "proposed_action": "SUPERSEDE",
  "requires_review": true
}
```

The model never mutates persistent data. Store model, prompt version, latency, and token use. Route low-confidence and all destructive actions to review.

## 14. Policy engine

Policies may match on memory type, source, trust level, relationship, confidence, age, validity, explicit/inferred status, subject, predicate, metadata, sensitivity, and prior review outcomes.

Policies may recommend keep, merge, supersede, expire, quarantine, delete, review, ignore, or label.

Policies are versioned, prioritized, deterministic, testable in dry-run mode, and auditable. Conflicts must be surfaced rather than silently resolved.

Example:

```yaml
name: newer_explicit_user_preference_wins
enabled: true
priority: 100
match:
  memory_type: user_preference
  relationship: CONTRADICTS
  newer_memory:
    explicit: true
action:
  type: SUPERSEDE
  approval_required: true
```

## 15. Review experience

Each review item displays both memories, claims, source systems/IDs/timestamps, validity, confidence, similarity, relationship, explanation, policy, expected impact, retrieval comparison, and audit preview.

Actions:

- approve recommendation;
- change action;
- keep both;
- merge;
- supersede either memory;
- expire;
- quarantine;
- soft-delete;
- reject;
- dismiss;
- create a policy from the decision.

Review actions must be idempotent and recoverable.

## 16. Retrieval regression tests

Users define a query, expected memories, prohibited memories, and `top_k`. Memora retrieves before resolution, simulates or applies the resolution in temporary state, retrieves again, displays the difference, and stores the result.

```yaml
query: "Which subscription plan does the customer use?"
expected:
  - "Premium plan"
prohibited:
  - "Basic plan"
top_k: 5
```

## 17. API surface

Base path: `/api/v1`

### Workspaces

- `POST /workspaces`
- `GET /workspaces/{workspace_id}`

### Imports

- `POST /workspaces/{workspace_id}/imports/json`
- `POST /workspaces/{workspace_id}/imports/csv`
- `POST /workspaces/{workspace_id}/imports/postgres`
- `GET /workspaces/{workspace_id}/imports`
- `GET /workspaces/{workspace_id}/imports/{import_id}`

### Memories

- `GET /workspaces/{workspace_id}/memories`
- `POST /workspaces/{workspace_id}/memories`
- `GET /workspaces/{workspace_id}/memories/{memory_id}`
- `PATCH /workspaces/{workspace_id}/memories/{memory_id}`
- `GET /workspaces/{workspace_id}/memories/{memory_id}/events`
- `GET /workspaces/{workspace_id}/memories/{memory_id}/relationships`

### Scans

- `POST /workspaces/{workspace_id}/scans`
- `GET /workspaces/{workspace_id}/scans`
- `GET /workspaces/{workspace_id}/scans/{scan_id}`
- `POST /workspaces/{workspace_id}/scans/{scan_id}/cancel`
- `POST /workspaces/{workspace_id}/scans/{scan_id}/retry`

### Reviews

- `GET /workspaces/{workspace_id}/reviews`
- `GET /workspaces/{workspace_id}/reviews/{review_id}`
- `POST /workspaces/{workspace_id}/reviews/{review_id}/resolve`
- `POST /workspaces/{workspace_id}/reviews/{review_id}/dismiss`
- `POST /workspaces/{workspace_id}/reviews/{review_id}/create-policy`

### Policies

- `GET /workspaces/{workspace_id}/policies`
- `POST /workspaces/{workspace_id}/policies`
- `GET /workspaces/{workspace_id}/policies/{policy_id}`
- `PATCH /workspaces/{workspace_id}/policies/{policy_id}`
- `POST /workspaces/{workspace_id}/policies/{policy_id}/test`

### Retrieval and audit

- `POST /workspaces/{workspace_id}/retrieval-tests`
- `GET /workspaces/{workspace_id}/retrieval-tests/{test_id}`
- `GET /workspaces/{workspace_id}/audit-events`
- `GET /workspaces/{workspace_id}/audit-events/export`
- `GET /health`
- `GET /ready`

## 18. Technology stack

- Python 3.12
- FastAPI
- Pydantic v2
- SQLAlchemy 2 async
- Alembic
- PostgreSQL 16
- pgvector
- Dramatiq and Redis
- Streamlit for MVP UI
- httpx, tenacity, structlog
- pytest, pytest-asyncio, testcontainers
- Ruff, mypy, coverage
- Docker and Docker Compose

The Streamlit UI must call the API and never access the database directly.

## 19. Provider adapters

```python
from typing import Protocol, TypeVar
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

class LLMAdapter(Protocol):
    async def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        temperature: float = 0.0,
    ) -> T: ...

class EmbeddingAdapter(Protocol):
    async def embed(self, texts: list[str]) -> list[list[float]]: ...
```

Credentials come from environment variables. Tests use fake adapters. Provider code must not leak into domain services. Calls require timeout, retry, and structured validation.

## 20. Security and observability

MVP requirements:

- no secrets in source control;
- redact memory content from logs by default;
- workspace isolation at repository level;
- parameterized database access;
- configurable upload limits;
- restrictive CORS defaults;
- no unauthenticated mutations in production mode;
- structured JSON logs with request, workspace, scan, memory, duration, and outcome identifiers;
- metrics for imports, normalization, embeddings, scans, candidates, classification, tokens, errors, findings, review approvals, resolutions, and retrieval tests;
- `/health` for process liveness and `/ready` for dependency readiness.

## 21. Quality targets

Create at least 150 labeled pairs spanning duplicates, contradictions, supersessions, temporal differences, scope differences, compatible facts, partial overlaps, unrelated facts, inferences, expirations, sensitive records, summaries, and ambiguous cases.

Initial internal targets:

- duplicate precision at least 95%;
- contradiction precision at least 85%;
- supersession precision at least 85%;
- false destructive recommendation rate below 2%;
- structured-output validity at least 99%;
- duplicate review-item rate below 1%.

North-star metric:

> Percentage of harmful memory retrievals prevented without suppressing valid context.

## 22. Implementation phases

### Phase 0: repository foundation

Deliver Python project, FastAPI, PostgreSQL/pgvector, Redis, worker, Alembic, health endpoints, structured logging, tests, and Docker Compose.

Exit:

- `docker compose up --build` starts all services;
- `/health` and `/ready` pass;
- local CI-equivalent checks pass.

### Phase 1: ingestion and inspection

Deliver workspace/import/source/canonical models, JSON/CSV import, memory APIs, explorer, and sample generator.

Exit: import, search, and filter 1,000 records with row-level validation errors.

### Phase 2: normalization and embeddings

Deliver adapters, fake providers, claim extraction/versioning, embeddings, and retryable background work.

### Phase 3: candidates and classification

Deliver candidate retrieval, deterministic rules, LLM classifier, evaluation dataset, scans, and metrics.

### Phase 4: review and resolution

Deliver review queue, transactional resolutions, immutable events, reversal, and idempotency.

### Phase 5: policies and retrieval tests

Deliver policy CRUD/dry-runs/conflict detection and before/after retrieval comparisons.

## 23. MVP definition of done

A user can start the stack, create a workspace, import 1,000 memories, inspect them, run a scan, review duplicate/contradiction/supersession findings, approve and reverse a resolution, inspect the audit trail, define and test a policy, compare retrieval behavior, and run all automated tests.

## 24. Current Codex assignment

Implement **Phase 0 only**.

Required output:

1. repository structure;
2. `pyproject.toml`;
3. FastAPI application;
4. configuration module;
5. PostgreSQL/pgvector configuration;
6. Redis and Dramatiq worker;
7. async SQLAlchemy session;
8. Alembic setup;
9. `/health` and `/ready`;
10. Dockerfile and Docker Compose;
11. `.env.example`;
12. structured logging;
13. initial tests;
14. setup README;
15. Makefile commands `up`, `down`, `migrate`, `test`, `lint`, and `format`.

Constraints:

- no memory-domain features;
- no authentication;
- no frontend;
- no external API key needed for tests;
- keep API handlers thin;
- use full typing and UTC timestamps;
- finish with created files and exact verification commands.

## 25. Open decisions after prototype

- Batch scanner, write-time gateway, or both.
- Whether canonical state lives in Memora or remains in source stores.
- First production connector.
- YAML, JSON, or visual policy authoring.
- Source-authority ranking.
- Single versus multiple claims per memory.
- Predefined memory-category schemas.
- Thresholds for future automatic non-destructive resolution.
- Derivative-deletion verification design.
- Pricing by memories, scans, agents, or workspaces.
