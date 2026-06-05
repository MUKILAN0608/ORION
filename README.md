<div align="center">

# ORION

**Ontology-native Research Intelligence Orchestration Network**

*Validator-first autonomous scientific orchestration for evidence-grounded research intelligence*

<br/>

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-1f6feb?style=flat-square)](https://langchain-ai.github.io/langgraph/)
[![Kafka](https://img.shields.io/badge/Kafka-Events-231F20?style=flat-square&logo=apachekafka&logoColor=white)](https://kafka.apache.org/)
[![Pinecone](https://img.shields.io/badge/Pinecone-Vectors-000000?style=flat-square)](https://www.pinecone.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

<br/>

[Overview](#overview) ·
[Capabilities](#capabilities) ·
[Architecture](#architecture) ·
[Pipeline](#research-pipeline) ·
[Quick Start](#quick-start) ·
[API](#api-reference) ·
[Docs](#documentation)

</div>

---

## Overview

**ORION** is a production-grade research orchestration platform that transforms a scientific topic and mission constraints into auditable, publication-oriented outputs: ranked literature, gap dossiers, problem-native methodology blueprints, benchmark protocols, and governed scientific reports.

Where general-purpose LLM assistants optimize for **fluent prose**, ORION optimizes for **operational-ecosystem fidelity** — ensuring that retrieval, methodology, benchmarks, and synthesis belong to the same real-world scientific domain as the stated mission.

> **Governing invariant:** *Validator authority overrides generation.*  
> When ontology locks, contamination firewalls, or phase-ordering checks fail, synthesis **halts** rather than emitting cross-domain content.

### The problem ORION solves

Automated research systems routinely fail in ways invisible to casual readers but fatal to expert reviewers:

| Failure mode | Consequence | ORION mitigation |
|:-------------|:------------|:-----------------|
| Ontology collapse | Maritime topics inherit NLP benchmarks or drone-vision metrics | Immutable mission ontology lock + 2000-family domain registry |
| Literature contamination | Papers match on transformer/RL vocabulary, not operational ecosystem | Ontology-native ranking; semantic similarity explicitly **last** |
| Shallow summaries | Title aggregation without architecture or deployment insight | 15+ structured fields per paper (deep literature intelligence) |
| Benchmark leakage | BLEU/BM25/WeatherBench appear in non-native missions | Mission-native benchmark firewall + lineage cards |
| Novelty inflation | Unsupported originality claims | HGFC collision detection + evidence-linked gap dossiers |
| Opaque orchestration | Skipped or reordered pipeline steps | 18-phase ledger + publication-safe execution lineage |

### What a completed run delivers

| Output | Description |
|--------|-------------|
| Scientific report | Publication-oriented markdown with validator-first governance |
| Gap dossier | Evidence-grounded research gap linked to ranked references |
| Methodology blueprint | Problem-native steps, evaluation checks, deployment touchpoints |
| Ranked references | Multi-provider literature with ontology-native scores |
| Benchmark protocol | Mission-aligned metrics and datasets (firewall-approved) |
| Phase ledger | Auditable record of all 18 execution phases |
| Execution lineage | Stage timing and publication-safe pipeline summary |

---

## Capabilities

<table>
<tr>
<td width="50%" valign="top">

### Governance and domains

- **18-phase immutable execution contract** — phases 0–11 must complete before literature retrieval
- **World-scale domain taxonomy** — 2,000+ canonical scientific families
- **Domain immutability core** — operational ecosystem lock after mission routing
- **Contamination firewalls** — forbidden cross-domain terms stripped pre-synthesis
- **Trust / execution gate** — fail-closed checklist before report emission
- **Zero-contamination audits** — non-bypassable validator authority

### Literature intelligence

- **Multi-provider orchestration** — arXiv, Semantic Scholar, OpenAlex, CORE, Springer, Serp, tier-3 aggregators
- **Ontology-native filter** — pre- and post-rank against locked mission graph
- **Deep per-paper extraction** — objective, architecture, benchmarks, deployment, failure modes, limitations
- **Evidence ledger** — canonical structured store linking refs to gap and novelty artifacts
- **Recency and authority scoring** — composite rank with operational alignment dominant

</td>
<td width="50%" valign="top">

### Cognition and memory

- **QIPSR** — quantum-inspired probabilistic semantic reasoning; methodology clustering; uncertainty-aware routing
- **HGFC** — hybrid graph-vector retrieval; novelty fingerprints; tiered governance verdicts
- **L0–L4 memory** — Pinecone (validated), Redis/FAISS (episodic), NetworkX/Neo4j (graph), quarantine, swarm TTL
- **ADSM** — advanced distributed semantic memory with replay snapshots
- **Session analysis** — LangGraph-integrated semantic transition events

### Orchestration and interface

- **12-stage vNext pipeline** — mission routing through memory store
- **40+ domain specialist agents** — routed by scientific family registry
- **Kafka event bus** — replayable workflow, semantic, and swarm events
- **MCP JSON-RPC server** — standardized scientific tool invocation
- **Orion X workspace** — literature galaxy, methodology pipeline, analytics, PDF export
- **Async jobs + WebSocket streams** — live orchestration telemetry

</td>
</tr>
</table>

---

## Architecture

### Layered scientific stack

```mermaid
flowchart TB
    subgraph client [Client Layer]
        UI[Orion X React Workspace]
    end

    subgraph api [API Layer — FastAPI :8000]
        R1[vNext routes]
        R2[Memory / Cognition]
        R3[Distributed / MCP / Swarm]
    end

    subgraph core [Scientific Core]
        VN[orion_vnext_system — 12 stages]
        GOV[ORION X Governance — 18 phases]
        AGT[Research Agents]
        LIT[Literature Orchestrator]
    end

    subgraph intel [Intelligence Engines]
        QIPSR[QIPSR Semantic Engine]
        HGFC[HGFC Graph Cognition]
        MEM[Unified Memory L0–L4]
    end

    subgraph infra [Infrastructure]
        PC[Pinecone]
        RD[Redis]
        KF[Kafka]
        GM[Gemini LLM]
    end

    UI --> api --> VN
    VN --> GOV & AGT & LIT
    VN --> QIPSR & HGFC & MEM
    MEM --> PC & RD
    VN -.-> KF
    VN --> GM
```

### End-to-end request flow

```mermaid
sequenceDiagram
    participant U as Researcher
    participant UI as Orion X UI
    participant API as FastAPI
    participant VN as vNext Pipeline
    participant Gov as Governance
    participant Lit as Literature APIs
    participant Mem as Memory L0–L4
    participant LLM as Gemini

    U->>UI: Topic + constraints
    UI->>API: POST /api/vnext/run
    API->>VN: execute_vnext_run()
    VN->>Gov: Phases 0–11 locks
    VN->>Mem: Retrieve prior context
    VN->>Lit: Multi-provider fetch
    VN->>VN: Gap, methodology, agents
    VN->>LLM: Governed report synthesis
    VN->>Mem: Store validated cycle
    VN-->>API: Report + refs + ledger
    API-->>UI: Sanitized JSON payload
```

<p align="center">
  <img src="docs/architecture/orion-full-workflow-diagram.png" alt="ORION full workflow — 12 stages and 18 phases" width="780" />
  <br/>
  <sub>Full workflow: 12-stage vNext pipeline embedded in 18-phase validator contract</sub>
</p>

### Subsystem map

| Layer | Package | Role |
|:------|:--------|:-----|
| API server | `api/` | HTTP routes, async job store, payload sanitization, OpenAPI |
| vNext pipeline | `orion_vnext_system.py` | Central 12-stage orchestrator |
| Agents | `agents/` | Goal, gap, literature, planner, eval, reflection, domain experts |
| Literature | `integrations/literature/` | Provider clients, ranking, cache, deep intelligence |
| QIPSR | `semantic_engine/` | Probabilistic embeddings, methodology clusters |
| HGFC | `orion_semantic_cognition/` | Graph retrieval, novelty governance, temporal evolution |
| ADSM | `orion_semantic_memory/` | Episodic memory, replay, Kafka sync |
| Unified memory | `orion_memory/` | Professional L0–L4 retrieve/store facade |
| Governance | `config/orion_x_*` | Domain registry, firewalls, execution core |
| Distributed | `orion_distributed_core/` | Kafka bus, MCP server, swarm, WebSockets |
| Expansion | `orion_expansion/` | RL orchestration, multimodal, OTEL (optional) |
| Frontend | `frontend/` | Orion X research workspace |

**Diagram assets:** [Architecture SVG](docs/architecture/ORION_ARCHITECTURE.svg) · [Portrait SVG](docs/architecture/ORION_ARCHITECTURE_PORTRAIT.svg) · [Methodology PNG](docs/methodology/orion-methodology-diagram.png) · [Mermaid source](docs/architecture/ORION_SYSTEM_DIAGRAM.md)

---

## Research pipeline

ORION executes a **12-stage operational pipeline** embedded inside an **18-phase immutable execution contract**. Stages are logged via `orion_stage_logging.py`; phases are recorded in an auditable **phase ledger**.

### Twelve-stage vNext pipeline

| # | Stage key | Title | Primary function |
|:-:|:----------|:------|:-----------------|
| 1 | `mission_and_routing` | Mission & ontology routing | Ontology lock, domain registry, immutable execution graph |
| 2 | `memory_web_quantum` | Memory, literature & QIPSR | Retrieve, multi-provider fetch, corpus stabilize, semantic session |
| 3 | `core_semantic_graph_agents` | Semantic / graph intelligence | Citation trends, web signals, specialist agents |
| 4 | `goal_and_literature` | Goal & literature synthesis | Research objectives, literature digest |
| 5 | `gap_and_novelty` | Gap analysis & novelty | Gap dossier, novelty assessment, HGFC governance |
| 6 | `domain_experts` | Domain expert briefs | Routed specialists (`agents/powerful/*`) |
| 7 | `fusion_and_hypotheses` | Fusion & hypotheses | Interdisciplinary fusion, testable hypotheses |
| 8 | `plan_evaluate_reflect` | Plan, evaluate & reflect | Methodology blueprint, metrics, reflection |
| 9 | `integrity_and_hallucination` | Integrity checks | Hallucination prevention, scientific council |
| 10 | `report_and_governor` | Report & governor | Final report, benchmark governor, validator audit |
| 11 | `publication_agents` | Publication readiness | Impact estimation (optional, power mode) |
| 12 | `memory_store` | Memory store & finalize | Persist cycle to L0/L1; attach profiling |

### Eighteen-phase validator contract

Phases **0–11 are mandatory before Phase 12** (literature retrieval). Out-of-order execution is rejected when the scientific execution core is enabled.

<details>
<summary><b>View all 18 phases</b></summary>

| Phase | Name | Scientific function |
|:-----:|:-----|:--------------------|
| 0 | Previous-failure memory validation | Block repeated contaminated signatures from prior runs |
| 1 | Mission ontology lock | Seal registry key, mission ontology, immutable graph |
| 2 | Scientific domain lock | Resolve canonical family from world-scale taxonomy |
| 3 | Problem statement extraction | Lock explicit problem tokens and statement text |
| 4 | Scientific gap extraction | Lock gap summary and gap tokens from evidence |
| 5 | Methodology family lock | Bind methodology lineage to domain profile |
| 6 | Benchmark family lock | Classify mission-native benchmark family |
| 7 | Deployment family lock | Bind deployment environment and hardware assumptions |
| 8 | Operational environment lock | Seal latency, safety, and human-role constraints |
| 9 | Universal template purge | Remove generic ML lifecycle scaffolds |
| 10 | Forbidden contamination elimination | Strip cross-domain terms per execution profile |
| 11 | Ontology-compatible retrieval whitelist | Activate filter before any paper fetch |
| 12 | Literature retrieval | Multi-provider orchestrated fetch and rank |
| 13 | Literature intelligence extraction | Deep per-paper structured schema |
| 14 | Problem-native methodology generation | Domain-conditioned methodology blueprint |
| 15 | Benchmark generation | Firewall-approved metrics and datasets |
| 16 | Scientific writing | Governed report sections |
| 17 | Ontology-native cluster generation | Human-readable literature cluster labels |
| 18 | Validator audit | Master + execution + zero-contamination audits |

</details>

Full specification: [docs/methodology/METHODOLOGY.md](docs/methodology/METHODOLOGY.md)

---

## Memory model

ORION implements a **five-tier professional memory architecture**. Generated novelty is quarantined at L3 and never auto-promoted to L0.

| Tier | Identifier | Backends | Purpose |
|:----:|:-----------|:---------|:--------|
| **L0** | Validated scientific | Pinecone | Shared long-term validated research vectors |
| **L1** | Episodic distributed | Redis, FAISS, Chroma | Per-workflow episodes, replay, swarm shared state |
| **L2** | Graph cognition | NetworkX, Neo4j (optional) | Scientific graph, hybrid retrieval, GraphRAG |
| **L3** | Novelty quarantine | Redis, FAISS | Generated content held until HGFC validation |
| **L4** | Swarm ephemeral | Redis TTL | Short-lived swarm coordination |

### HGFC novelty governance tiers

| Tier | Meaning |
|:-----|:--------|
| `accept` | Novelty within originality thresholds |
| `monitor` | Accepted with elevated collision — watch subsequent passes |
| `diverge` | Force semantic divergence before synthesis |
| `explore_sparse` | Reject + sparse topology / bridge exploration |
| `reject` | Recursive collapse or critical collision |

Storage reference: [docker/DATABASES.md](docker/DATABASES.md) · API: `GET /api/memory/architecture`

---

## Technology stack

| Layer | Components |
|:------|:-----------|
| **Runtime** | Python 3.10+, FastAPI, Uvicorn, Pydantic v2 |
| **Orchestration** | LangGraph, phase ledger, execution lineage |
| **Embeddings / ML** | PyTorch, sentence-transformers, FlagEmbedding, FAISS |
| **Semantic NLP** | PennyLane (variational encoding), Qiskit (optional) |
| **LLM** | Google Gemini (`google-generativeai`) |
| **Frontend** | React 19, TypeScript, Vite, Cytoscape, Recharts, Firebase |
| **Vector store** | Pinecone (L0, required) |
| **Cache / episodic** | Redis, diskcache |
| **Graph** | NetworkX (default), Neo4j Aura (optional) |
| **Events** | Apache Kafka (aiokafka), Redis Streams (optional) |
| **Workers** | Celery, Ray (optional swarm offload) |
| **Observability** | OpenTelemetry, Prometheus (expansion layer) |
| **Containers** | Docker Compose; Helm/K8s under `deploy/` |

---

## Quick start

### Prerequisites

| Requirement | Notes |
|:------------|:------|
| Python 3.10+ | Virtual environment strongly recommended |
| Node.js 20+ | Frontend dev server (Vite) |
| Pinecone API key | Required for L0 long-term memory |
| Gemini API key | Required for report generation |
| Redis | Recommended for episodic memory and HGFC quarantine |
| Docker | Required for Kafka; optional for full container deploy |

### Installation

```bash
# Clone
git clone https://github.com/MUKILAN0608/orion.git
cd orion

# Environment
cp .env.example .env
# Set PINECONE_API_KEY and GEMINI_API_KEY in .env

# Python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend && npm install && cd ..

# Verify
export PYTHONPATH="$(pwd)"
python3 -c "import fastapi; from orion_vnext_system import run_orion_vnext; print('ORION ready')"
```

### Launch

```bash
bash scripts/start_orion_web.sh
```

| Service | URL |
|:--------|:----|
| Research UI | http://127.0.0.1:5173 |
| API health | http://127.0.0.1:8000/health |
| OpenAPI docs | http://127.0.0.1:8000/docs |
| Kafka UI | http://127.0.0.1:8080 *(when Kafka enabled)* |

<details>
<summary><b>Alternative run modes</b></summary>

**Fast local** — skip Kafka and distributed layer:

```bash
ORION_LOCAL_DEV_FAST=1 bash scripts/start_orion_web.sh
```

**Production** — API serves built frontend:

```bash
cd frontend && npm run build && cd ..
ORION_UI_MODE=production bash scripts/start_orion_web.sh
```

**API only:**

```bash
source .venv/bin/activate && export PYTHONPATH="$(pwd)"
ORION_API_PORT=8000 python3 -m api.main
```

**CLI pipeline:**

```bash
source .venv/bin/activate && export PYTHONPATH="$(pwd)"
python3 -c "
import asyncio
from orion_vnext_system import run_orion_vnext
r = asyncio.run(run_orion_vnext('Your research topic', strict_domain_lock=True))
print(r.get('final_report','')[:2500])
"
```

</details>

---

## Configuration

Minimum `.env` variables:

```env
PINECONE_API_KEY=your_pinecone_key
GEMINI_API_KEY=your_gemini_key
ORION_REDIS_URL=redis://localhost:6379/0
```

<details>
<summary><b>Full configuration reference</b></summary>

#### Memory and storage

| Variable | Purpose |
|:---------|:--------|
| `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `PINECONE_NAMESPACE` | L0 validated vectors (dimension 1024) |
| `ORION_REDIS_URL` | L1 episodic, L3 quarantine, L4 swarm |
| `ORION_SEMMEM_REDIS`, `ORION_SEMMEM_PINECONE`, `ORION_SEMMEM_FAISS` | ADSM layer toggles |
| `ORION_NEO4J_URI`, `ORION_NEO4J_USER`, `ORION_NEO4J_PASSWORD` | Optional L2 durable graph |

#### Governance

| Variable | Purpose |
|:---------|:--------|
| `ORION_X_STRICT` | Validator-first ORION X contracts |
| `ORION_DOMAIN_IMMUTABILITY` | Fail-closed domain lock |
| `ORION_CRITICAL_DOMAIN_FIREWALL` | Cross-domain literature block |
| `ORION_STRICT_DOMAIN_ENFORCEMENT` | Full firewall enforcement |

#### Distributed orchestration

| Variable | Purpose |
|:---------|:--------|
| `ORION_DISTRIBUTED_ENABLED` | MCP + semantic events |
| `ORION_KAFKA_ENABLED` | Real Kafka bus (`127.0.0.1:9092` host / `kafka:9092` Docker) |
| `ORION_SWARM_ENABLED` | Hierarchical swarm agents |
| `ORION_KAFKA_PAUSE_DURING_VNEXT` | Pause consumers during long pipeline runs |

#### Execution profiles

| Variable | Purpose |
|:---------|:--------|
| `ORION_LOCAL_DEV_FAST=1` | UI-only dev without Kafka |
| `ORION_REPORT_FAST_PATH=true` | Faster reports, governance retained |
| `ORION_MAX_POWER_MODE=true` | Deep agents, extended literature |

Complete list: [`.env.example`](.env.example)

</details>

---

## API reference

**Base URL:** `http://127.0.0.1:8000`

### Core research

| Method | Endpoint | Description |
|:-------|:---------|:------------|
| `POST` | `/api/vnext/run` | Synchronous full pipeline |
| `POST` | `/api/vnext/run/async` | Background job (returns `job_id`) |
| `GET` | `/api/vnext/run/status/{job_id}` | Poll async job |
| `POST` | `/api/vnext/briefing` | Interactive briefing chat |

**Example request:**

```bash
curl -s -X POST http://127.0.0.1:8000/api/vnext/run \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Federated learning for privacy-preserving medical imaging",
    "constraints": "DICOM integration; reader workflow latency under 30s",
    "strict_domain_lock": true,
    "agent_mode": "hybrid"
  }' | python3 -m json.tool
```

### Module endpoints

| Prefix | Capabilities |
|:-------|:-------------|
| `/api/memory/*` | L0–L4 retrieve, store, health, replay |
| `/api/cognition/*` | HGFC hybrid retrieve, novelty govern, graph topology |
| `/semantic/*` | QIPSR analyze, retrieve, topology, uncertainty |
| `/api/distributed/*` | Workflows, agent invoke, WebSocket streams, DLQ |
| `/api/mcp` | JSON-RPC 2.0 — `tools/list`, `tools/call` |
| `/api/swarm/*` | Cluster coordination, agent spawn, workflow start |
| `/api/expansion/*` | RL orchestration, multimodal index, telemetry replay |
| `/api/saas/*` | Governance benchmarks and firewall probes |

### MCP scientific tools (selection)

`orion.gap_discovery` · `orion.research_planner` · `orion.literature_retrieval` · `orion.qipsr_analysis` · `orion.vnext_pipeline` · `orion.memory_retrieve` · `orion.hgfc.govern_novelty` · `orion.swarm.execute`

### Health checks

```bash
curl -s http://127.0.0.1:8000/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/memory/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/cognition/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/distributed/health | python3 -m json.tool
```

---

## Pipeline outputs

| Field | Description |
|:------|:------------|
| `final_report` | Primary governed scientific report (markdown) |
| `gap_dossier` | Evidence-grounded gap analysis |
| `plan` | Technical methodology and experimental design |
| `methodology_blueprint` | Structured steps, evaluation checks, deployment touchpoints |
| `ranked_references` | Literature with metadata and relevance scores |
| `research_gap_contract` | Locked gap statement and tokens |
| `ontology_lock` | Domain family, registry key, forbidden terms |
| `phase_ledger` | Per-phase completion audit trail |
| `execution_lineage` | Publication-safe stage summary |
| `profiling.stage_seconds` | Per-stage timing telemetry |
| `distributed.workflow_id` | Workflow ID when distributed mode active |

---

## Orion X workspace

The React frontend (`frontend/src/orion-x/`) provides a full research environment:

| Module | Function |
|:-------|:---------|
| Research composer | Topic, constraints, domain lock, agent mode selection |
| Literature galaxy | Interactive paper map with cluster visualization |
| Methodology pipeline | Problem-native workflow stages with anchor evidence |
| Gap & novelty panels | Structured gap contract and novelty intelligence |
| Knowledge graph | Cytoscape-based scientific graph exploration |
| Analytics dashboard | Pipeline metrics, stage timing, KPI strips |
| Export | PDF publication export, report section views |
| Auth (optional) | Firebase login and cloud research session sync |

---

## Project structure

```
orion/
├── api/                         FastAPI routes and job runner
├── frontend/                    Orion X React workspace (Vite + TypeScript)
├── agents/                      Core agents + agents/powerful/ domain specialists
├── config/                      ORION X governance, domain registry, pipeline tuning
├── integrations/                Literature providers and Semantic Scholar client
├── semantic_engine/             QIPSR probabilistic semantic engine
├── orion_vnext_system.py        Main 12-stage pipeline entry point
├── orion_distributed_core/      Kafka, MCP, swarm, WebSocket hub
├── orion_semantic_memory/       ADSM distributed semantic memory
├── orion_semantic_cognition/    HGFC graph cognition and novelty governance
├── orion_memory/                Unified professional memory facade (L0–L4)
├── orion_expansion/             Advanced expansion layer (optional)
├── orion_saas_governance/       SaaS validation envelope
├── docker/                      Images, compose, DATABASES.md
├── scripts/                       start_orion_web.sh, kafka/, docker/, tools/
├── tests/                         Unit tests + tests/e2e/ integration gates
└── docs/
    ├── architecture/            SVG diagrams, workflow PNGs, Mermaid source
    ├── methodology/             Full methods spec, paper-ready text
    └── guides/                  Operational runbooks
```

> Core Python modules at the repository root (`gemini_client.py`, governance modules, etc.) preserve `PYTHONPATH` import compatibility.

---

## Documentation

| Document | Description |
|:---------|:------------|
| [docs/README.md](docs/README.md) | Documentation hub |
| [FULL_WORKFLOW.md](docs/guides/FULL_WORKFLOW.md) | End-to-end operational guide |
| [METHODOLOGY.md](docs/methodology/METHODOLOGY.md) | Journal-grade methods specification |
| [PAPER_METHODOLOGY.md](docs/methodology/PAPER_METHODOLOGY.md) | Paper-ready Section 3 and figure captions |
| [DATABASES.md](docker/DATABASES.md) | Storage layer mapping |
| [scripts/README.md](scripts/README.md) | Script reference |

**Package documentation:** [Distributed Core](orion_distributed_core/README.md) · [Memory](orion_memory/README.md) · [HGFC](orion_semantic_cognition/README.md) · [Expansion](orion_expansion/README.md) · [QIPSR](semantic_engine/README.md)

---

## Testing

```bash
source .venv/bin/activate
export PYTHONPATH="$(pwd)"

python3 -m unittest discover -s tests -p "test_*.py" -q
python3 -m unittest tests.test_expansion tests.test_expansion_capabilities -q
python3 -m unittest discover -s tests/e2e -q
```

---

## Deployment

```bash
# Kafka + Kafka UI
bash scripts/kafka/start_kafka.sh
python3 scripts/kafka/init_kafka_topics.py

# Full Docker stack
bash scripts/docker/docker-up.sh

# Optional expansion dependencies
bash scripts/install-expansion-deps.sh
```

| Environment | Kafka bootstrap | Redis URL |
|:------------|:----------------|:----------|
| Host dev | `127.0.0.1:9092` | `redis://localhost:6379/0` |
| Docker network | `kafka:9092` | `redis://redis:6379/0` |

---

## Troubleshooting

| Symptom | Cause | Fix |
|:--------|:------|:----|
| Kafka startup errors | Broker not running | `bash scripts/kafka/start_kafka.sh` or `ORION_LOCAL_DEV_FAST=1` |
| Gemini API failures | Missing/leaked key | New key from Google AI Studio; update `.env` |
| Empty literature | Rate limits | Set `SEMANTIC_SCHOLAR_API_KEY`; tune `ORION_POWER_ARXIV_DELAY_SECONDS` |
| Pinecone errors | Missing index/key | Verify `PINECONE_*`; dimension must be 1024 |
| Consumer rebalance | Long vNext run | `ORION_KAFKA_PAUSE_DURING_VNEXT=true`; extend session timeouts |
| Stuck consumer groups | Join timeout | `bash scripts/kafka/reset_kafka_consumer_groups.sh` |

Stage logs: `docker logs -f orion-backend 2>&1 | grep -E 'ORION STAGE|ORION SUB'`

---

## Contributing

1. Fork the repository and branch from `main`.
2. Preserve validator-first semantics — do not bypass governance gates in production paths.
3. Never commit `.venv/`, `node_modules/`, or `.env` (see `.gitignore`).
4. Run `python3 -m unittest discover -s tests -q` before opening a PR.
5. For domain registry or execution-phase changes, open an issue first.

---

## Citation

If you use ORION in academic work, please cite:

```bibtex
@software{orion2026,
  title   = {ORION: Ontology-native Research Intelligence Orchestration Network},
  author  = {Mukilan A. M},
  year    = {2026},
  url     = {https://github.com/MUKILAN0608/orion}
}
```

---

## License

[MIT License](LICENSE) — Copyright (c) 2026 Mukilan A.M

---

<div align="center">

<sub><strong>ORION</strong> — operational ecosystem fidelity over template fluency</sub>

</div>
