# ORION

**Ontology-native Research Intelligence Orchestration Network**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![React 19](https://img.shields.io/badge/React-19-61DAFB.svg)](https://react.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

ORION is a validator-first autonomous scientific orchestration platform. It produces mission-aligned research intelligence across a world-scale domain taxonomy: multi-source literature synthesis, evidence-grounded gap analysis, problem-native methodology blueprints, benchmark-aligned evaluation design, and publication-oriented scientific reports.

Unlike general-purpose LLM research assistants that optimize for semantic fluency and template completion, ORION enforces **operational-ecosystem fidelity** before retrieval, generation, or synthesis. The governing invariant is explicit: **validator authority overrides generation**. When ontology, contamination, or phase-ordering checks fail, the pipeline halts rather than emitting cross-domain content.

---

## Table of contents

- [Overview](#overview)
- [Design principles](#design-principles)
- [System architecture](#system-architecture)
- [Research pipeline](#research-pipeline)
- [Memory model](#memory-model)
- [Technology stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the application](#running-the-application)
- [API reference](#api-reference)
- [Pipeline outputs](#pipeline-outputs)
- [Project structure](#project-structure)
- [Documentation](#documentation)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

ORION addresses a class of failures common in automated research planning that are invisible to casual readers but critical to expert reviewers:

| Failure mode | ORION response |
|--------------|----------------|
| Ontology collapse (wrong domain inheritance) | Immutable mission ontology lock and scientific domain registry |
| Literature contamination (AI-stack similarity only) | Ontology-native ranking; operational alignment weighted above embedding overlap |
| Shallow literature summaries | Structured per-paper intelligence extraction (15+ fields per reference) |
| Benchmark cross-contamination | Mission-native benchmark firewall and lineage cards |
| Unsupported novelty inflation | HGFC collision detection and evidence-linked gap dossiers |
| Non-reproducible orchestration | 18-phase execution ledger and publication-safe execution lineage |

The platform combines:

- A **12-stage vNext operational pipeline** (user-visible orchestration)
- An **18-phase scientific execution contract** (validator-visible, non-bypassable before literature retrieval)
- **QIPSR** (quantum-inspired probabilistic semantic reasoning) for uncertainty-aware semantic analysis
- **HGFC** (hybrid graph-centric federated semantic cognition) for graph-native retrieval and novelty governance
- A **tiered research memory model** (L0–L4) with validated long-term storage and episodic workflow memory
- Optional **distributed orchestration** via Apache Kafka, MCP JSON-RPC tools, and hierarchical swarm agents

---

## Design principles

1. **Operational ecosystem over AI-stack similarity** — Routing asks whether a mission belongs to the same real-world scientific ecosystem, not whether it shares transformer or RL vocabulary.
2. **Semantic similarity is explicitly last** — Literature ranking places operational and ontology alignment above bare embedding overlap.
3. **Problem-native methodology** — Methodology is derived from locked problem statements, scientific gaps, and domain execution profiles—not from a universal ML lifecycle template.
4. **Evidence before claim** — Gap dossiers, novelty assessments, and benchmark recommendations are grounded in ranked references and structured extractions.
5. **Composable engines** — QIPSR, HGFC, distributed core, and expansion layer extend the pipeline without replacing validator-first governance.
6. **Extend, do not replace** — Distributed events and MCP contracts wrap existing LangGraph and vNext logic; core scientific modules remain auditable.

---

## System architecture

```mermaid
flowchart TB
    subgraph input [Input]
        T[Research topic and constraints]
    end

    subgraph governance [Governance Layer]
        OL[Mission ontology lock]
        DI[Domain immutability]
        PL[18-phase execution ledger]
    end

    subgraph evidence [Evidence Layer]
        LO[Literature orchestrator]
        ONF[Ontology-native filter]
        EL[Evidence ledger]
        QIPSR[QIPSR semantic analysis]
    end

    subgraph cognition [Cognition Layer]
        HGFC[HGFC hybrid retrieval and novelty governance]
        SI[Scientific intelligence agents]
        GAP[Gap and novelty intelligence]
    end

    subgraph synthesis [Synthesis Layer]
        PLAN[Mission-native methodology blueprint]
        EVAL[Evaluation and reflection]
        REP[Scientific report generation]
    end

    subgraph audit [Audit Layer]
        SEC[Scientific execution core audit]
        TG[Trust and execution gate]
    end

    subgraph client [Client and API]
        UI[React Orion X workspace]
        API[FastAPI application]
    end

    T --> OL --> DI --> PL
    UI --> API --> PL
    PL --> LO --> ONF --> EL
    EL --> QIPSR --> HGFC --> SI --> GAP
    GAP --> PLAN --> EVAL --> REP
    REP --> SEC --> TG
    TG --> UI
```

### Subsystem responsibilities

| Subsystem | Package | Responsibility |
|-----------|---------|----------------|
| API server | `api/` | HTTP routes, job store, payload sanitization, static UI in production |
| vNext pipeline | `orion_vnext_system.py` | 12-stage orchestration, agent coordination, report emission |
| Research agents | `agents/` | Goal, gap, literature, planner, evaluation, reflection, 40+ domain specialists |
| Literature | `integrations/literature/` | Multi-provider retrieval, caching, deep intelligence, ranking |
| QIPSR | `semantic_engine/` | Probabilistic semantic encoding, methodology clustering, session analysis |
| HGFC | `orion_semantic_cognition/` | Graph topology, hybrid retrieval, novelty tiers, temporal evolution |
| ADSM | `orion_semantic_memory/` | Distributed semantic memory, episodic index, replay |
| Unified memory | `orion_memory/` | Professional L0–L4 facade for retrieve/store/health |
| Governance | `config/orion_x_*` | Domain registry, firewalls, execution core, report quality |
| Distributed core | `orion_distributed_core/` | Kafka event bus, MCP server, swarm, WebSocket streams |
| Expansion | `orion_expansion/` | Optional RL orchestration, multimodal indexing, OTEL, analytics |
| Frontend | `frontend/` | Orion X research workspace, exports, literature visualizations |

Architecture diagrams: [landscape SVG](docs/architecture/ORION_ARCHITECTURE.svg) · [portrait SVG](docs/architecture/ORION_ARCHITECTURE_PORTRAIT.svg) · [workflow PNG](docs/architecture/orion-full-workflow-diagram.png) · [methodology PNG](docs/methodology/orion-methodology-diagram.png)

---

## Research pipeline

### Twelve-stage vNext pipeline

Each stage is logged via `orion_stage_logging.py` and mirrored in execution lineage (`orion_execution_lineage.py`).

| Stage | Key | Purpose |
|-------|-----|---------|
| 1 | `mission_and_routing` | Mission ontology lock, benchmark lineage, domain agents, immutable execution graph |
| 2 | `memory_web_quantum` | Memory retrieve, literature fetch, corpus stabilization, QIPSR session analysis |
| 3 | `core_semantic_graph_agents` | Web signals, citation trends, semantic and graph specialist intelligence |
| 4 | `goal_and_literature` | Research goal understanding; literature digest for gap and novelty |
| 5 | `gap_and_novelty` | Scientific gap dossier, novelty assessment, methodology context |
| 6 | `domain_experts` | Routed domain specialists produce mission-aligned briefs |
| 7 | `fusion_and_hypotheses` | Interdisciplinary fusion and testable hypotheses |
| 8 | `plan_evaluate_reflect` | Mission-native plan, evaluation metrics, reflection; methodology blueprint |
| 9 | `integrity_and_hallucination` | Integrity checks, hallucination prevention, scientific council |
| 10 | `report_and_governor` | Final report, benchmark-native governor, validator-first gates |
| 11 | `publication_agents` | Publication readiness and impact estimation (optional in power mode) |
| 12 | `memory_store` | Persist research cycle; attach profiling and API payload |

### Eighteen-phase scientific execution contract

Phases 0–11 must complete before literature retrieval (phase 12). Phase transitions are recorded in a phase ledger; out-of-order execution is rejected when the scientific execution core is enabled.

| Phase | Name |
|-------|------|
| 0 | Previous-failure memory validation |
| 1 | Mission ontology lock |
| 2 | Scientific domain lock |
| 3 | Problem statement extraction |
| 4 | Scientific gap extraction |
| 5 | Methodology family lock |
| 6 | Benchmark family lock |
| 7 | Deployment family lock |
| 8 | Operational environment lock |
| 9 | Universal template purge |
| 10 | Forbidden contamination elimination |
| 11 | Ontology-compatible retrieval whitelist |
| 12 | Literature retrieval |
| 13 | Literature intelligence extraction |
| 14 | Problem-native methodology generation |
| 15 | Benchmark generation |
| 16 | Scientific writing |
| 17 | Ontology-native cluster generation |
| 18 | Validator audit |

Full methods specification: [docs/methodology/METHODOLOGY.md](docs/methodology/METHODOLOGY.md)

---

## Memory model

ORION uses a five-tier professional memory architecture (documented in [orion_memory/README.md](orion_memory/README.md)):

| Tier | ID | Technology | Purpose |
|------|-----|------------|---------|
| L0 | Validated scientific | Pinecone | Shared long-term validated research vectors |
| L1 | Episodic distributed | Redis, FAISS, Chroma (optional) | Per-workflow episodes, replay, swarm shared state |
| L2 | Graph cognition | NetworkX, Neo4j (optional) | Scientific graph, hybrid retrieval, GraphRAG |
| L3 | Novelty quarantine | Redis, FAISS | Generated novelty held until explicit validation |
| L4 | Swarm ephemeral | Redis TTL | Short-lived swarm coordination state |

Generated novelty is never promoted to L0 without passing HGFC governance. Storage mapping: [docker/DATABASES.md](docker/DATABASES.md).

---

## Technology stack

| Layer | Technologies |
|-------|--------------|
| Runtime | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 |
| Orchestration | LangGraph, custom phase ledger, execution lineage |
| Embeddings / ML | PyTorch, sentence-transformers, FlagEmbedding, FAISS |
| Semantic / quantum NLP | PennyLane (variational encoding), Qiskit (optional) |
| LLM | Google Gemini (`google-generativeai`) |
| Frontend | React 19, TypeScript, Vite, React Router, Cytoscape, Recharts |
| Vector store | Pinecone (required for L0) |
| Cache / episodic | Redis, diskcache |
| Graph | NetworkX (default), Neo4j Aura (optional) |
| Events | Apache Kafka (aiokafka / kafka-python), optional Redis Streams |
| Workers | Celery, Ray (optional swarm offload) |
| Auth / sync | Firebase (frontend) |
| Observability | OpenTelemetry, Prometheus (expansion layer) |
| Containers | Docker, Compose; Helm/K8s under `deploy/` |

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| Python 3.10 or newer | Virtual environment recommended |
| Node.js 20 or newer | Required for frontend development server |
| pip / venv | Backend dependency installation |
| Pinecone API key | Required for long-term research memory (L0) |
| Google Gemini API key | Required for report generation and deep literature review |
| Redis | Strongly recommended for episodic memory and HGFC quarantine |
| Docker | Required for Kafka stack; optional for full containerized deployment |
| Semantic Scholar API key | Optional; improves rate limits |

---

## Installation

### 1. Obtain the source

```bash
git clone https://github.com/YOUR_USERNAME/orion.git
cd orion
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set at minimum:

```env
PINECONE_API_KEY=your_pinecone_api_key
GEMINI_API_KEY=your_gemini_api_key
```

### 3. Install Python dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Optional expansion layer (RL, multimodal, advanced analytics):

```bash
bash scripts/install-expansion-deps.sh
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

### 5. Verify installation

```bash
export PYTHONPATH="$(pwd)"
python3 -c "import fastapi; from orion_vnext_system import run_orion_vnext; print('OK')"
```

---

## Configuration

All environment variables are documented in [`.env.example`](.env.example). The following groups govern typical deployments.

### Memory and storage

| Variable | Purpose |
|----------|---------|
| `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `PINECONE_NAMESPACE` | L0 validated vector memory |
| `ORION_REDIS_URL` | Episodic memory, HGFC quarantine, swarm state |
| `ORION_SEMMEM_REDIS`, `ORION_SEMMEM_PINECONE`, `ORION_SEMMEM_FAISS` | ADSM layer toggles |
| `ORION_NEO4J_URI`, `ORION_NEO4J_USER`, `ORION_NEO4J_PASSWORD` | Optional durable graph (Aura or local) |

### Governance

| Variable | Purpose |
|----------|---------|
| `ORION_X_STRICT` | Enable validator-first ORION X report and execution contracts |
| `ORION_DOMAIN_IMMUTABILITY` | Fail-closed domain lock after mission routing |
| `ORION_CRITICAL_DOMAIN_FIREWALL` | Block cross-domain literature and narrative leakage |
| `ORION_STRICT_DOMAIN_ENFORCEMENT` | Enforce full domain firewall set |

### Cognition

| Variable | Purpose |
|----------|---------|
| `ORION_HGFC_ENABLED` | Hybrid graph-centric cognition layer |
| `ORION_HGFC_COLLISION_THRESHOLD` | Novelty collision sensitivity (default 0.72) |
| `ORION_HGFC_FAISS_COLLISION` | In-process FAISS collision index |

### Distributed orchestration

| Variable | Purpose |
|----------|---------|
| `ORION_DISTRIBUTED_ENABLED` | MCP coordination and semantic event emission |
| `ORION_KAFKA_ENABLED` | Use Kafka producer and consumer (requires broker) |
| `ORION_KAFKA_BOOTSTRAP` | Broker address (`127.0.0.1:9092` on host; `kafka:9092` in Docker) |
| `ORION_SWARM_ENABLED` | Hierarchical multi-agent swarm layer |

### Execution profiles

| Variable | Purpose |
|----------|---------|
| `ORION_LOCAL_DEV_FAST=1` | Disable Kafka and distributed layer for rapid UI development |
| `ORION_REPORT_FAST_PATH=true` | Reduce report refinement loops while retaining governance |
| `ORION_MAX_POWER_MODE=true` | Deep agents, extended literature, longer runs |

### Frontend authentication

| Variable | Purpose |
|----------|---------|
| `VITE_FIREBASE_*` | Firebase web app credentials for Orion X login and cloud sync |
| `VITE_REQUIRE_AUTH` | Require authentication before accessing `/app` routes |

---

## Running the application

### Standard development (API + UI)

```bash
bash scripts/start_orion_web.sh
```

| Service | Default URL |
|---------|-------------|
| Research UI | http://127.0.0.1:5173 |
| API health | http://127.0.0.1:8000/health |
| API OpenAPI | http://127.0.0.1:8000/docs |
| Kafka UI | http://127.0.0.1:8080 (when Kafka enabled) |

### Fast local mode (no Kafka)

```bash
ORION_LOCAL_DEV_FAST=1 bash scripts/start_orion_web.sh
```

### Production mode (API serves built frontend)

```bash
cd frontend && npm run build && cd ..
ORION_UI_MODE=production ORION_API_PORT=8000 bash scripts/start_orion_web.sh
```

### API only

```bash
source .venv/bin/activate
export PYTHONPATH="$(pwd)"
ORION_API_PORT=8000 python3 -m api.main
```

### CLI pipeline execution

```bash
source .venv/bin/activate
export PYTHONPATH="$(pwd)"
python3 -c "
import asyncio
from orion_vnext_system import run_orion_vnext
result = asyncio.run(run_orion_vnext(
    'Your research topic',
    strict_domain_lock=True,
    constraints='Optional mission constraints',
))
print(result.get('final_report', '')[:3000])
"
```

---

## API reference

Base URL: `http://127.0.0.1:8000` (default).

### Core research endpoints

#### `POST /api/vnext/run`

Execute the full vNext pipeline synchronously.

Request body:

```json
{
  "topic": "Real-time maritime autonomous navigation in congested fairways",
  "constraints": "COLREG-compliant; sub-second helm latency",
  "strict_domain_lock": true,
  "agent_mode": "hybrid",
  "selected_domains": []
}
```

#### `POST /api/vnext/run/async`

Start a background pipeline job. Returns `job_id` for polling.

#### `GET /api/vnext/run/status/{job_id}`

Poll async job status and result.

#### `POST /api/vnext/briefing`

Interactive briefing chat over an existing or in-progress research session.

### Memory endpoints (`/api/memory`)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/memory/architecture` | Tier diagram and governance rules |
| GET | `/api/memory/health` | Full-stack memory health report |
| POST | `/api/memory/retrieve` | Professional retrieve across L0–L4 |
| POST | `/api/memory/store` | Store validated research cycle |
| GET | `/api/memory/replay/{snapshot_id}` | ADSM replay snapshot |

### Cognition endpoints (`/api/cognition`)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/cognition/health` | HGFC readiness |
| POST | `/api/cognition/retrieve` | Hybrid graph-vector retrieval |
| POST | `/api/cognition/govern-novelty` | Full novelty governance pipeline |
| GET | `/api/cognition/graph/topology` | Graph analytics and bridge discovery |

### Semantic endpoints (`/semantic`)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/semantic/analyze` | QIPSR semantic analysis |
| POST | `/semantic/analyze/stream` | Streaming QIPSR analysis |
| POST | `/semantic/retrieve` | Semantic neighborhood retrieval |
| POST | `/semantic/topology` | Topology and dependency analysis |

### Distributed endpoints (`/api/distributed`)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/distributed/health` | Bus backend, DLQ, MCP tool count |
| POST | `/api/distributed/workflows/start` | Start MCP-coordinated workflow |
| POST | `/api/distributed/agents/invoke` | Invoke registered MCP agent |
| WS | `/api/distributed/ws/{workflow_id}` | Live orchestration event stream |

### MCP server (`/api/mcp`)

JSON-RPC 2.0 interface supporting `initialize`, `tools/list`, `tools/call`, and registered ORION scientific tools (`orion.gap_discovery`, `orion.vnext_pipeline`, `orion.memory_retrieve`, and others).

### Example: synchronous run

```bash
curl -s -X POST http://127.0.0.1:8000/api/vnext/run \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Federated learning for privacy-preserving medical imaging",
    "strict_domain_lock": true
  }' | python3 -m json.tool
```

### Health checks

```bash
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/api/memory/health
curl -s http://127.0.0.1:8000/api/cognition/health
curl -s http://127.0.0.1:8000/api/distributed/health
curl -s http://127.0.0.1:8000/api/expansion/health
```

---

## Pipeline outputs

A successful vNext run returns a JSON payload including:

| Field | Description |
|-------|-------------|
| `final_report` / `research_proposal_markdown` | Primary scientific report |
| `gap_dossier` | Evidence-grounded research gap analysis |
| `plan` | Technical methodology and experimental design |
| `methodology_blueprint` | Structured steps, evaluation checks, deployment touchpoints, anchor papers |
| `ranked_references` | Literature with metadata and relevance scores |
| `research_gap_contract` | Locked gap statement and tokens |
| `ontology_lock` | Domain family, registry key, forbidden terms, immutable graph flag |
| `phase_ledger` | Per-phase completion status for audit |
| `execution_lineage` | Publication-safe stage summary |
| `profiling.stage_seconds` | Per-stage timing telemetry |
| `distributed.workflow_id` | Workflow identifier when distributed mode is active |
| `research_pipeline_warnings` | Non-fatal degradation and recovery notices |

---

## Project structure

```
orion/
├── api/                         FastAPI application and route modules
├── frontend/                    React + Vite Orion X research workspace
├── agents/                      Core and domain-specialist research agents
├── config/                      ORION X governance, domain registry, pipeline tuning
├── integrations/                Literature provider clients and orchestration
├── semantic_engine/             QIPSR probabilistic semantic engine
├── orion_vnext_system.py        Main 12-stage pipeline entry point
├── orion_distributed_core/      Kafka event bus, MCP server, swarm intelligence
├── orion_semantic_memory/       ADSM distributed semantic memory
├── orion_semantic_cognition/    HGFC graph-centric cognition and novelty governance
├── orion_memory/                Unified professional memory facade (L0–L4)
├── orion_expansion/             Advanced expansion layer (optional)
├── orion_saas_governance/       SaaS validation envelope
├── memmory/                     Vector store integration helpers
├── docker/                      Container images, compose files, storage documentation
├── deploy/                      Kubernetes and Helm assets (expansion)
├── scripts/                     Startup, Kafka, Docker, and build tooling
├── tests/                       Unit and integration test suites
│   └── e2e/                     End-to-end and release-gate tests
└── docs/                        Architecture, methodology, and operational guides
    ├── architecture/            System and workflow diagrams
    ├── methodology/             Scientific methods and paper-ready text
    └── guides/                  Operational runbooks
```

Core Python modules (`gemini_client.py`, governance modules, and related files) reside at the repository root to preserve `PYTHONPATH` import compatibility across the existing codebase.

---

## Documentation

| Document | Description |
|----------|-------------|
| [docs/README.md](docs/README.md) | Documentation index |
| [docs/guides/FULL_WORKFLOW.md](docs/guides/FULL_WORKFLOW.md) | End-to-end operational guide |
| [docs/methodology/METHODOLOGY.md](docs/methodology/METHODOLOGY.md) | Full scientific methods specification |
| [docs/methodology/PAPER_METHODOLOGY.md](docs/methodology/PAPER_METHODOLOGY.md) | Paper-ready methodology section and figure captions |
| [docs/architecture/ORION_SYSTEM_DIAGRAM.md](docs/architecture/ORION_SYSTEM_DIAGRAM.md) | Mermaid architecture source |
| [docker/DATABASES.md](docker/DATABASES.md) | Storage layer mapping |
| [scripts/README.md](scripts/README.md) | Script reference |
| [orion_distributed_core/README.md](orion_distributed_core/README.md) | Kafka, MCP, and swarm |
| [orion_memory/README.md](orion_memory/README.md) | Memory tier model |
| [orion_semantic_cognition/README.md](orion_semantic_cognition/README.md) | HGFC cognition layer |
| [orion_expansion/README.md](orion_expansion/README.md) | Expansion layer capabilities |
| [semantic_engine/README.md](semantic_engine/README.md) | QIPSR semantic engine |

---

## Testing

```bash
source .venv/bin/activate
export PYTHONPATH="$(pwd)"

# Unit and integration tests
python3 -m unittest discover -s tests -p "test_*.py" -q

# Expansion layer (requires optional dependencies)
python3 -m unittest tests.test_expansion tests.test_expansion_capabilities -q

# End-to-end and release gates
python3 -m unittest discover -s tests/e2e -q
```

---

## Deployment

### Kafka infrastructure

```bash
bash scripts/kafka/start_kafka.sh
python3 scripts/kafka/init_kafka_topics.py
```

Compose file: `docker/compose/docker-compose.kafka.yml` (symlinked at repository root).

### Full Docker stack

```bash
bash scripts/docker/docker-up.sh
```

See [docker/DATABASES.md](docker/DATABASES.md) for service hostnames inside and outside containers.

### Environment-specific notes

- **Host development:** `ORION_KAFKA_BOOTSTRAP=127.0.0.1:9092`, `ORION_REDIS_URL=redis://localhost:6379/0`
- **Docker network:** `ORION_KAFKA_BOOTSTRAP=kafka:9092`, `ORION_REDIS_URL=redis://redis:6379/0`
- **Neo4j:** Neo4j Aura (cloud) recommended; local profile available via Docker compose

---

## Troubleshooting

| Symptom | Likely cause | Resolution |
|---------|--------------|------------|
| API fails on startup with Kafka errors | Broker not running | Run `bash scripts/kafka/start_kafka.sh` or set `ORION_LOCAL_DEV_FAST=1` |
| `GEMINI_API_KEY` errors | Missing or leaked key | Create a new key in Google AI Studio; update `.env`; restart API |
| Empty literature results | Provider rate limits or missing SS key | Set `SEMANTIC_SCHOLAR_API_KEY`; increase `ORION_POWER_ARXIV_DELAY_SECONDS` |
| Pinecone errors on memory store | Missing API key or index | Verify `PINECONE_*` variables and index dimension (1024) |
| Frontend cannot reach API | Port conflict or CORS | Check `ORION_API_PORT`; verify `ORION_CORS_ORIGINS` includes UI origin |
| Long pipeline consumer timeouts | Kafka rebalance during vNext | Enable `ORION_KAFKA_PAUSE_DURING_VNEXT=true`; extend session timeouts in `.env` |
| Stuck Kafka consumer groups | Rebalance or join timeout | Run `bash scripts/kafka/reset_kafka_consumer_groups.sh` |

Structured stage logs (when `ORION_VNEXT_DETAILED_STAGE_LOGS=true`):

```bash
# Filter pipeline stage output
docker logs -f orion-backend 2>&1 | grep -E 'ORION STAGE|ORION SUB'
```

---

## Contributing

1. Fork the repository and create a feature branch from `main`.
2. Maintain validator-first semantics; do not bypass governance gates in production paths.
3. Run the test suite before submitting a pull request.
4. For changes to domain registry, execution phases, or governance contracts, open an issue before implementation.
5. Follow existing naming and module conventions; match the documentation level of surrounding code.

---

## License

This project is licensed under the [MIT License](LICENSE).

Copyright (c) 2026 Mukilan A.M
