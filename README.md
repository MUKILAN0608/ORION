# ORION — Autonomous Scientific Research Intelligence

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/UI-React-61dafb)](https://react.dev/)
[![Docker](https://img.shields.io/badge/deploy-Docker-2496ED)](https://www.docker.com/)

ORION is an **agentic research system** that combines multi-agent reasoning, literature retrieval, **quantum-inspired probabilistic semantics (QIPSR)**, ontology-stable governance, gap and novelty analysis, experimental planning, evaluation, integrity checks, and **publication-oriented** report synthesis.

**Repository:** [github.com/MUKILAN0608/orion](https://github.com/MUKILAN0608/orion)

```bash
git clone https://github.com/MUKILAN0608/orion.git
cd orion
```

---

## Quick start (Docker — recommended)

```bash
cp .env.example .env   # add GEMINI_API_KEY, optional S2/Pinecone keys
bash scripts/docker-up.sh
```

| Service | URL |
|---------|-----|
| **React UI** | http://localhost:5173 |
| **FastAPI backend** | http://localhost:8000 |
| **API docs** | http://localhost:8000/docs |
| **Kafka UI** | http://localhost:8080 |

```bash
# Follow logs during a research run
docker logs -f orion-backend
```

---

## Current system (2026)

ORION today is a **fully ontology-native, validator-first autonomous scientific intelligence platform** — a scientific operating system, not a proposal generator, template synthesizer, or embedding-only retrieval engine.

**Mission integrity always overrides generation complexity.**

### System identity

| Principle | Implementation |
|-----------|----------------|
| Ontology-native reasoning | Mission lock → vSTRICT collapse → **universal ontology governance** (no `general_ml` / `generic_ai` collapse) |
| Validator-first synthesis | Benchmark lineage firewall → template firewall → deployment realism → graceful degradation |
| Contamination-free memory | **HGFC** graph governance + **ADSM** episodic isolation + **universal core** firewalls |
| Publication-grade output | Plan → evaluation → integrity stack → governor → optional self-critique → structured proposal |

### Advanced Expansion Layer (`orion_expansion/`)

Enabled with `ORION_EXPANSION_ENABLED=true`. Seven production modules integrated with MCP, Kafka, swarm, HGFC, and QIPSR:

| Component | Capability |
|-----------|------------|
| Self-improving orchestration | RL-lite agent selection, branch pruning, workflow optimization |
| Multimodal intelligence | PDF/figure/table fusion (PyMuPDF when installed) |
| Observability | Spans, workflow replay, Kafka `orion.expansion.events` |
| Cloud deployment | K8s / Helm / Terraform skeletons under `deploy/` |
| Domain swarms | Healthcare, robotics, cybersecurity, climate, wireless, RL, quantum, bioinformatics |
| Distributed analytics | Clustering, citations, publication trends |
| Graph-native engine | GraphRAG via HGFC, Neo4j citation traversal |

API: `/api/expansion/*` · MCP: `orion.expansion.orchestrate`, `orion.expansion.graphrag`, `orion.expansion.analytics`

**Install all optional stacks:**

```bash
bash scripts/install-expansion-deps.sh
# or: pip install -r requirements-expansion.txt
```

Verify: `curl http://localhost:8000/api/expansion/capabilities`

See [orion_expansion/README.md](orion_expansion/README.md).

### Layered architecture (current)

```
┌──────────────────────────────────────────────────────────────────────────┐
│  React UI (5173)  ·  Streamlit (legacy)  ·  FastAPI /docs (8000)          │
└───────────────────────────────┬──────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────────────────┐
│  ORION vNext pipeline (orion_vnext_system.py)                               │
│  mission → literature → QIPSR → collapse → universal core → gap/plan/report │
└───┬─────────────┬─────────────┬─────────────┬─────────────┬────────────────┘
    │             │             │             │             │
    ▼             ▼             ▼             ▼             ▼
 semantic_    orion_saas_   orion_         orion_         orion_
 engine       governance    semantic_      semantic_      distributed_
 (QIPSR)      (universal    cognition      memory         core
              core)         (HGFC)         (ADSM)         (Kafka/MCP/swarm)
    │             │             │             │             │
    └─────────────┴─────────────┴─────────────┴─────────────┘
                              │
                    orion_memory (unified L0–L4 facade)
                              │
         Pinecone · Redis · FAISS · Neo4j Aura · Kafka · (optional Chroma)
```

### Memory stack (unified)

| Tier | Store | Package | Role |
|------|-------|---------|------|
| **L0** | Pinecone | `memmory/vector_store.py` | Validated long-term research cycles |
| **L1** | Redis + FAISS | `orion_semantic_memory/` (ADSM) | Episodic workflow memory, replay, collision index |
| **L2** | NetworkX / Neo4j | `orion_semantic_cognition/` (HGFC) | Graph-native scientific cognition, hybrid retrieval |
| **L3** | Quarantine / federation | HGFC + ADSM | Cross-user novelty isolation |
| **L4** | Swarm shared state | `orion_distributed_core/swarm/` | Queen/cluster specialist evidence |

**Facade:** `orion_memory/` — `professional_retrieve_context` / `professional_store_cycle` orchestrates L0 → HGFC → ADSM for vNext.

### Universal core governance (`orion_saas_governance/`)

Enabled with `ORION_SAAS_GOVERNANCE=true`. Wired into vNext after ontology lock, literature, semantic collapse, novelty, and plan/report synthesis.

| Engine | Function |
|--------|----------|
| `universal_ontology_governance_engine` | Preserves mission ontology; blocks blending and embedding-driven switching |
| `universal_benchmark_lineage_engine` | Metrics/baselines only from task ontology; blocks BM25/DPR/RL/forecast leakage |
| `ontology_constrained_graph_governance` | Graph traversal: lineage before semantic similarity (HGFC) |
| `ontology_pure_domain_router` | Domain activation from lineage, not embedding proximity |
| `global_semantic_continuity_engine` | Stabilizes reasoning trajectories globally |
| `template_memory_firewall` | Blocks forecast/RL/retrieval template leakage |
| `ontology_native_literature_engine` | Lineage-weighted paper filtering |
| `graceful_governance_engine` | Isolates bad branches; avoids catastrophic halt |
| `deployment_realism_envelope` | Latency, compute, throughput, robustness mandates |
| `universal_novelty_governance_engine` | Saturation-aware, deployment-grounded novelty |

**Priority order:** mission ontology → ontology lineage → benchmark lineage → modality → semantic continuity → literature → graceful governance → deployment realism → synthesis sophistication.

**Grade output:** each vNext run can return `saas_governance` / `universal_core` with STRONG/WEAK dimension tiers.

### Databases & infrastructure (Docker)

| Service | Port | Purpose |
|---------|------|---------|
| **Backend** | 8000 | FastAPI + vNext + all governance packages |
| **Frontend** | 5173 | React UI (swarm, distributed, vNext runs) |
| **Redis** | 6379 | ADSM episodes, HGFC quarantine, swarm state |
| **Kafka** | 9092 | Workflow events, semantic memory, novelty governance |
| **Kafka UI** | 8080 | Topic inspection |
| **Neo4j Aura** | cloud (`neo4j+s://…`) | Temporal graph + HGFC scientific graph (from `.env`) |
| **Pinecone** | cloud | L0 vector research memory |

Details: [docker/DATABASES.md](docker/DATABASES.md)

### HTTP API (current surface)

| Prefix | Purpose |
|--------|---------|
| `/vnext/run` | Full research pipeline |
| `/semantic/*` | QIPSR analyze, retrieve, topology, uncertainty |
| `/api/cognition/*` | HGFC health, hybrid retrieve, novelty govern |
| `/api/memory/*` | Unified professional memory health + retrieve |
| `/api/saas/*` | Universal core health, architecture, benchmark firewall, literature harden |
| `/api/expansion/*` | Orchestration, multimodal, analytics, GraphRAG, telemetry replay |
| `/api/swarm/*` | Swarm clusters and evidence |
| `/api/distributed/*` | Kafka/MCP distributed health |
| `/api/mcp` | MCP JSON-RPC |

### Recommended `.env` flags (current production profile)

```bash
# Core
GEMINI_API_KEY=...
ORION_SAAS_GOVERNANCE=true
ORION_VSTRICT_LITE=true
ORION_STRONG_SCORING=true

# Memory
ORION_HGFC_ENABLED=true
ORION_SEMANTIC_MEMORY_ENABLED=true
ORION_SEMMEM_REDIS=true
ORION_SEMMEM_PINECONE=true
ORION_SEMMEM_FAISS=true
ORION_SEMMEM_NEO4J=true
ORION_HGFC_NEO4J=true
ORION_NEO4J_URI=neo4j+s://YOUR_INSTANCE.databases.neo4j.io

# Distributed
ORION_KAFKA_ENABLED=true
ORION_DISTRIBUTED_ENABLED=true
```

### Verify the running system

```bash
curl -s http://localhost:8000/health
curl -s http://localhost:8000/api/saas/health
curl -s http://localhost:8000/api/cognition/health
curl -s http://localhost:8000/api/memory/health
curl -s http://localhost:8000/api/expansion/health
python3 -m unittest tests.test_saas_governance tests.test_semantic_cognition tests.test_expansion -q
```

After code changes, rebuild the backend container:

```bash
bash scripts/docker-rebuild-backend.sh
```

---

## What's new (current improvements)

Recent major additions to the codebase:

| Improvement | Description |
|-------------|-------------|
| **QIPSR semantic engine** | Full `semantic_engine/` package — multi-hypothesis superposition, PennyLane variational encoding, fast/power/ultra tiers, probabilistic retrieval, topology, LangGraph nodes |
| **vSTRICT-LITE collapse** | Controlled semantic collapse: superposition → ontology filter → confidence weighting → decoherence → stable collapse → constrained generation |
| **Strong-scoring governance** | Raises weak/moderate scores to **STRONG** tiers (ontology precision, coherence, literature credibility, calibrated plan scores) |
| **Zero-flaw governance** | Stricter **10/10** targets (0.90–0.95 ontology, graceful degradation, template-free synthesis, pure domain routing) |
| **Precision stabilization** | Mission-native ontology inference, trajectory dominance, confidence-stabilized synthesis |
| **Benchmark lineage** | Modality-native benchmark cards with forbidden cross-domain metrics |
| **QIPSR literature methodology** | Embedding-based paper clustering (no hardcoded regex taxonomy) for gap/novelty agents |
| **Distributed core** | MCP JSON-RPC server, Kafka event bus (in-memory or aiokafka), semantic message contracts |
| **Swarm intelligence** | Queen → cluster leads → specialists, semantic voting, dynamic spawning, Kafka coordination topics |
| **React frontend** | vNext runs, results tabs, **Swarm panel**, **Distributed/MCP panel**, live health polling |
| **FastAPI server** | `/semantic/*`, `/api/swarm/*`, `/api/distributed/*`, `/api/mcp`, vNext run endpoint |
| **Docker full stack** | Backend + frontend (nginx) + Kafka + Kafka UI via `docker-compose.yml` |
| **Distributed semantic memory (ADSM)** | Episodic + temporal graph + hierarchical layers + replay — Redis, Pinecone, FAISS, optional Chroma/Neo4j, Kafka `orion.semantic.memory.events` |
| **Hybrid graph-centric cognition (HGFC)** | Graph-primary scientific memory, federated novelty isolation, novelty governance, hybrid vector+graph retrieval — `orion_semantic_cognition/` |
| **Universal core / SaaS governance** | Ontology-native validator-first envelope across all domains — `orion_saas_governance/` |
| **Unified professional memory** | L0–L4 facade over Pinecone + HGFC + ADSM — `orion_memory/` |

> Deep dive: [semantic_engine/README.md](semantic_engine/README.md) · [orion_distributed_core/README.md](orion_distributed_core/README.md) · `orion_semantic_memory/` (ADSM) · `orion_semantic_cognition/` (HGFC) · `orion_saas_governance/` · `orion_memory/README.md`

---

## Table of contents

0. [Current system (2026)](#current-system-2026)
1. [What is implemented](#1-what-is-implemented)
2. [Architecture](#2-architecture)
3. [ORION vNext pipeline](#3-orion-vnext-pipeline)
4. [Semantic layer (QIPSR + collapse)](#4-semantic-layer-qipsr--collapse)
5. [Governance tiers](#5-governance-tiers)
6. [Distributed & swarm intelligence](#6-distributed--swarm-intelligence)
7. [Distributed semantic memory (ADSM)](#7-distributed-semantic-memory-adsm)
7.5. [Hybrid graph-centric cognition (HGFC)](#75-hybrid-graph-centric-cognition-hgfc)
7.6. [Universal core / SaaS-grade governance](#76-universal-core--saas-grade-governance)
7.7. [Advanced Expansion Layer](#77-advanced-expansion-layer)
8. [Trust, literature, and domain safety](#8-trust-literature-and-domain-safety)
9. [Outputs and artifacts](#9-outputs-and-artifacts)
10. [HTTP API & frontend](#10-http-api--frontend)
11. [Streamlit (legacy UI)](#11-streamlit-legacy-ui)
12. [Project structure](#12-project-structure)
13. [Environment variables](#13-environment-variables)
14. [Setup and run](#14-setup-and-run)
15. [Tests](#15-tests)
16. [Known issues](#16-known-issues)
17. [Security](#17-security)
18. [License](#18-license)

---

## 1. What is implemented

### Core research pipeline

| Area | Status | Location |
|------|--------|----------|
| **ORION vNext async pipeline** | ✅ | `orion_vnext_system.py` — mission → literature → QIPSR → collapse → gap/novelty → plan → evaluation → integrity → report |
| **Research proposal format** | ✅ | `report/research_proposal_format.py` — NSF/ERC-style structured proposal |
| **Dynamic synthesis report** | ✅ | `report/dynamic_vnext_report.py` |
| **Strict mode & mission anchor** | ✅ | `orion_strict_mode.py` |
| **Scientific intelligence** | ✅ | `agents/scientific_intelligence.py` — ranking, venue tiers, domain purity, methodology labels |
| **Task-native planner** | ✅ | `agents/planner_agent.py` — forecast vs non-forecast branches |
| **Report generator** | ✅ | `report/report_generator.py` — governor, release gate, task-conditioned math |
| **Literature orchestrator** | ✅ | `integrations/literature/` — OpenAlex, Semantic Scholar, arXiv, recency policy |
| **vNext specialist registry** | ✅ | `agents/vnext_agents.py` — 40+ specialists, hybrid mode |
| **Legacy LangGraph pipeline** | ✅ | `agents/coordinator_agent.py` — `main.py` / `run_test.py` |

### Semantic & governance (new)

| Area | Status | Location |
|------|--------|----------|
| **QIPSR engine** | ✅ | `semantic_engine/` — analyze, retrieve, topology, uncertainty, dependencies |
| **Quantum NLP service** | ✅ | `agents/quantum_nlp_service.py` — single vNext entry point |
| **vSTRICT-LITE** | ✅ | `vstrict_lite.py` — ontology registry, stable collapse, preventive validation |
| **Strong-scoring** | ✅ | `strong_scoring_governance.py` |
| **Zero-flaw** | ✅ | `zero_flaw_governance.py` |
| **Precision stabilization** | ✅ | `precision_stabilization.py` |
| **Benchmark lineage** | ✅ | `benchmark_lineage.py` |
| **Literature QIPSR methodology** | ✅ | `semantic_engine/literature_methodology_qipsr.py` |
| **Literature intelligence engine** | ✅ | `literature_intelligence_engine.py` |

### Distributed, swarm & UI (new)

| Area | Status | Location |
|------|--------|----------|
| **Distributed core (MCP + Kafka)** | ✅ | `orion_distributed_core/` |
| **Swarm coordinator** | ✅ | `orion_distributed_core/swarm/` |
| **FastAPI routes** | ✅ | `api/main.py`, `semantic_routes.py`, `cognition_routes.py`, `memory_routes.py`, `saas_routes.py`, `swarm_routes.py`, `distributed_routes.py`, `mcp_routes.py` |
| **React UI** | ✅ | `frontend/` — SwarmPanel, DistributedPanel, ResultTabs |
| **Docker stack** | ✅ | `docker-compose.yml`, `scripts/docker-up.sh` |
| **Distributed semantic memory (ADSM)** | ✅ | `orion_semantic_memory/` — episodic, temporal graph, replay, swarm shared state |
| **Hybrid graph-centric cognition (HGFC)** | ✅ | `orion_semantic_cognition/` — graph memory, novelty governance, federated isolation |
| **Universal core / SaaS governance** | ✅ | `orion_saas_governance/` — ontology, benchmark, graph, template, literature, graceful, deployment, novelty |
| **Unified professional memory (L0–L4)** | ✅ | `orion_memory/` — Pinecone + HGFC + ADSM facade for vNext |

---

## 2. Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  React UI (localhost:5173)  │  Streamlit (app.py)               │
└──────────────┬──────────────┴──────────────────────────────────┘
               │ HTTP / proxy
┌──────────────▼──────────────────────────────────────────────────┐
│  FastAPI (api/main.py) — port 8000                               │
│  /vnext/run  /semantic/*  /api/cognition/*  /api/memory/*      │
│  /api/saas/*  /api/swarm/*  /api/distributed/*  /api/mcp         │
└──────────────┬──────────────────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────────────────┐
│  ORION vNext (orion_vnext_system.py)                             │
│  Literature → QIPSR → vSTRICT → universal core → gap/plan/report │
└──────────────┬──────────────────────────────────────────────────┘
               │
     ┌─────────┴─────────┬──────────────┬──────────────┬───────────┐
     ▼                   ▼              ▼              ▼           ▼
 semantic_engine/  orion_saas_    orion_semantic_  orion_semantic_  orion_
 (QIPSR)           governance      cognition        memory           distributed_core/
                   (universal core) (HGFC)           (ADSM)           (Kafka/MCP/swarm)
                         │              │              │
                         └──────────────┴──────────────┘
                                        │
                              orion_memory/ (L0–L4 facade)
                                        │
                         Pinecone · Redis · FAISS · Neo4j · Kafka
```

**Memory layers (unified via `orion_memory/`):**

| Layer | Package | Role |
|-------|---------|------|
| **L0 — Long-term vector** | `memmory/vector_store.py` (Pinecone) | Past research cycles — `retrieve_context` / `store_research_cycle` |
| **L1 — Episodic** | `orion_semantic_memory/` (ADSM) | Per-workflow episodes, replay, FAISS collision |
| **L2 — Graph cognition** | `orion_semantic_cognition/` (HGFC) | Hybrid vector+graph retrieval, novelty governance |
| **Governance envelope** | `orion_saas_governance/` | Universal core firewalls on ontology, benchmarks, templates, literature |

### Execution paths

| Path | Entry | Use when |
|------|-------|----------|
| **A — Docker + React** | `bash scripts/docker-up.sh` → http://localhost:5173 | **Recommended** — full stack with swarm/MCP panels |
| **B — FastAPI + React (dev)** | `uvicorn api.main:app --reload` + `cd frontend && npm run dev` | Local development |
| **C — Streamlit** | `streamlit run app.py` | Legacy single-page UI |
| **D — LangGraph legacy** | `python main.py` | Tests / coordinator smoke |

For **current product behavior**, treat **Path A or B** as canonical.

---

## 3. ORION vNext pipeline

High-level order inside `OrionVNextSystem.run()`:

1. **Mission and routing** — Mission text, domain requirements, task decomposition, RL necessity detection, domain relevance filter, **ontology lock** (`vstrict_lite.lock_ontology`) → **universal core mission harden** (`saas_harden_after_ontology_lock`).
2. **Memory and web** — `orion_memory.professional_retrieve_context` (L0 Pinecone → L2 HGFC with ontology-constrained graph → L1 ADSM); Semantic Scholar brief; parallel evidence bundle.
3. **Ranking and intelligence** — **Ontology-native literature harden** (`saas_harden_literature`); RL literature gate; literature intelligence; benchmark intelligence; failure diagnostics.
4. **Semantic layer** — `analyze_quantum_semantics` (QIPSR) → **post-QIPSR memory merge** (ontology_lock passed to HGFC) → **`stable_ontology_collapse`** → **universal post-collapse** (ontology + continuity + benchmark lineage) → strong/zero-flaw envelope → specialists → optional debate/consensus.
5. **QIPSR literature methodology** — Embedding clusters for gap/novelty (when `ORION_QIPSR_METHODOLOGY=true`).
6. **Goal and literature summary** — `understand_goal`, `fetch_and_summarize`.
7. **Gap and novelty** — `find_gap`, `evaluate_novelty`, **HGFC governance** + **universal novelty governance** (saturation-aware, deployment-grounded).
8. **Domain experts and fusion** — Specialist briefs, interdisciplinary fusion, hypotheses.
9. **Plan, evaluate, reflect** — Task-native `create_plan` → **universal pre-synthesis gate** (benchmark + template + deployment + graceful); ontology alignment summary; RL sanitization.
10. **Integrity stack** — research_integrity, hallucination_prevention, scientific_critic, reproducibility_auditor, benchmark_validator.
11. **Execution gate** — Optional halt on thin literature (`ORION_HALT_ON_GATE_FAILURE`).
12. **Report** — `generate_report` → research governor → **universal report pre-synthesis** → optional self-critique.
13. **Publication agents** — publication_readiness, scopus, research_impact.
14. **Store and return** — `professional_store_cycle` (Pinecone + ADSM + HGFC); **`saas_governance` / `universal_core` grade report**; profiling; `research_proposal_markdown`; distributed workflow ID.

**Optional:** Swarm evidence pass when `ORION_SWARM_AUTO_ON_VNEXT=true` — swarm results written to **ADSM shared Redis** (`record_swarm_shared`).

`run_orion_vnext()` adds `executive_summary` and `structured_synthesis` (dynamic report).

---

## 4. Semantic layer (QIPSR + collapse)

### QIPSR (Quantum-Inspired Probabilistic Semantic Reasoning)

> Does **not** claim physical quantum cognition or qubit-based AGI. PennyLane is used for variational probabilistic encoding only.

**Representation:** \(|\psi\rangle = \sum_i \alpha_i |s_i\rangle\) with \(P(s_i) = |\alpha_i|^2 / \sum_j |\alpha_j|^2\)

| Tier | Env | Typical latency |
|------|-----|-----------------|
| Power (default) | `ORION_QIPSR_POWER_MODE=true` | 0.3–2 s cold, <0.1 s cached |
| Fast | `ORION_QIPSR_FAST_MODE=true` | ~0.1–1 s |
| Ultra | `ORION_QIPSR_ULTRA_FAST=true` | <0.05 s (hash only) |

**HTTP endpoints** (`/semantic/*`):

- `POST /semantic/analyze` — multi-hypothesis analysis
- `POST /semantic/retrieve` — probabilistic document ranking
- `POST /semantic/topology` — layout + traversal
- `POST /semantic/uncertainty` — entropy metrics
- `POST /semantic/dependencies` — influence graph
- `POST /semantic/analyze/stream` — NDJSON streaming

Full docs: **[semantic_engine/README.md](semantic_engine/README.md)**

### vSTRICT-LITE controlled collapse

```
QIPSR branches → ontology_filter → confidence_weighting
  → semantic_decoherence → stable_ontology_collapse → constrained_generation
```

- **Ontology-native benchmark registry** — forecasting, vision, NLP, IR, biometrics, RL, edge (forbidden cross-domain metrics per ontology)
- **Preventive validation** — validate → constrain → generate before specialist synthesis
- Enable: `ORION_VSTRICT_LITE=true`

---

## 5. Governance tiers

Governance layers **extend** vNext scoring and collapse — they do not replace core multi-agent algorithms.

### Strong-scoring (`ORION_STRONG_SCORING=true`)

| Engine | Target |
|--------|--------|
| High-precision ontology collapse | Blocks `general_ml`, `broad_nlp`; mission-native keys ≥ 0.80 |
| Deep semantic coherence | Alignment ≥ 0.80, coherence ≥ 0.75, uncertainty ≤ 0.30 |
| Template-free synthesis | Template detection ≤ 0.05 |
| High-tier evidence filter | NeurIPS/ICML/Nature-tier venue boost |
| Calibrated governance scoring | Plan dimensions ≥ 0.75–0.80 |

**File:** `strong_scoring_governance.py`

### Zero-flaw (`ORION_ZERO_FLAWR=true`)

Stricter **10/10** architecture on top of strong-scoring:

| Engine | Target |
|--------|--------|
| True ontology-native collapse | Precision ≥ **0.95**, drift ≤ **0.02** |
| Modality-native benchmark synthesizer | Lineage confidence ≥ **0.95** |
| Global semantic continuity | Alignment/coherence ≥ **0.90** |
| Graceful governance degradation | Survivability when halts relaxed |
| High-tier scientific evidence | Mean credibility ≥ **0.85** |
| Fully dynamic generation | Template prob ≤ **0.01** |
| Pure domain router | Routing purity ≥ **0.95** |

**File:** `zero_flaw_governance.py`

**Related:** `precision_stabilization.py`, `benchmark_lineage.py`, `literature_intelligence_engine.py`

---

## 6. Distributed & swarm intelligence

### Distributed core

- **MCP** — JSON-RPC 2.0 (`initialize`, `tools/list`, `tools/call`)
- **Kafka** — In-memory deque (dev) or **aiokafka** (production)
- **Topics** — `orion.semantic.events`, `orion.quantum_nlp.states`, `orion.workflow.execution`, …

| Endpoint | Description |
|----------|-------------|
| `GET /api/distributed/health` | Bus backend, DLQ, MCP tool count |
| `POST /api/distributed/workflows/start` | Start MCP workflow |
| `WS /api/distributed/ws/{workflow_id}` | Live orchestration stream |
| `GET /api/mcp/` | MCP server info |
| `POST /api/mcp` | JSON-RPC MCP |

**MCP tools:** `orion.gap_discovery`, `orion.qipsr_analysis`, `orion.vnext_pipeline`, `orion.literature_retrieval`, `orion.memory_retrieve`, …

Full docs: **[orion_distributed_core/README.md](orion_distributed_core/README.md)**

### Swarm intelligence

Hierarchical multi-agent coordination: **Queen → cluster leads → specialists**

| Component | Role |
|-----------|------|
| Coordinator | Orchestrates workflows |
| Decomposition | Splits tasks across clusters |
| Consensus | Semantic voting merge |
| Spawning | Dynamic specialist creation |
| Scheduler | Async parallel execution |

| Endpoint | Description |
|----------|-------------|
| `GET /api/swarm/health` | Swarm status, agent count |
| `GET /api/swarm/clusters` | Literature, semantic, planning, evaluation, governance, performance |
| `POST /api/swarm/workflows/start` | Start swarm workflow |
| `POST /api/swarm/decompose` | Decompose topic into subtasks |

**MCP tools:** `orion.swarm.execute`, `orion.swarm.decompose`  
**Kafka topics:** `orion.swarm.coordination`, `orion.swarm.tasks`, `orion.swarm.votes`

**React UI:** `frontend/src/components/SwarmPanel.tsx` — advantages, health, cluster status, workflow start.

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_SWARM_ENABLED` | `true` | Master swarm switch |
| `ORION_SWARM_AUTO_ON_VNEXT` | `false` | Auto swarm pass inside vNext |
| `ORION_SWARM_MAX_PARALLEL` | `8` | Scheduler concurrency |
| `ORION_DISTRIBUTED_ENABLED` | `true` | MCP + event emission |
| `ORION_KAFKA_ENABLED` | `false` | Real Kafka (Docker sets `true`) |

---

## 7. Distributed semantic memory (ADSM)

**Package:** `orion_semantic_memory/` — **Advanced Distributed Semantic Memory** extends Pinecone long-term memory with **workflow-scoped**, **multi-store** semantics integrated into MCP, Kafka, swarm, and QIPSR.

### Why use distributed memory?

| Need | How ADSM helps |
|------|----------------|
| **Cross-run continuity** | Episodes keyed by `workflow_id` survive beyond one Python process (Redis + Pinecone) |
| **Semantic continuity** | L0 raw → L1 compressed → L2 ontology pointer; uncertainty-aware compression |
| **Historical workflow recall** | List/replay episodes and **replay snapshots** per workflow |
| **Swarm coordination** | Shared swarm evidence blob in Redis linked to parent vNext `workflow_id` |
| **Observability** | Kafka topic `orion.semantic.memory.events` (`episode`, `graph`, `replay`, `sync`) |
| **Token-efficient retrieval** | QIPSR `retrieve_from_memory` merges Pinecone + ADSM auxiliary chunks |

ADSM does **not** replace `memmory/vector_store.py` — it **layers on top** for distributed, episodic, and replayable state.

### What gets stored

| Store | When enabled | Contents |
|-------|----------------|----------|
| **Redis** | `ORION_REDIS_URL` + `ORION_SEMMEM_REDIS=true` | Episode JSON, workflow episode list (trimmed), tail pointer, swarm shared JSON, replay snapshots |
| **Pinecone** | `ORION_SEMMEM_PINECONE=true` | L1 compressed episode vectors (`memory_kind: orion_semantic_episode`) |
| **FAISS (local)** | `ORION_SEMMEM_FAISS=true` | In-process episode vector shard (CPU) |
| **Chroma** | `ORION_SEMMEM_CHROMA=true` | Optional persistent L1 collection |
| **Neo4j** | `ORION_SEMMEM_NEO4J=true` | Optional temporal `FOLLOWS` edges between episode nodes |
| **NetworkX** | Always (in-process) | Temporal graph fallback when Neo4j is off |

### vNext integration points

```
retrieve_context (Pinecone)
       ↓
[optional] augment_vnext_memory_context  ← Redis/Chroma recent L1 for this workflow_id
       ↓
QIPSR analyze_quantum_semantics
       ↓
[optional] augment again (post-QIPSR uncertainty)
       ↓
… pipeline …
       ↓
store_research_cycle (Pinecone) + record_vnext_episode (ADSM) + save_replay_snapshot
```

Requires **`ORION_SEMANTIC_MEMORY_ENABLED=true`** and a **`workflow_id`** from `VNextDistributedSession` (distributed mode on a vNext run).

### HTTP & MCP

| Endpoint / tool | Purpose |
|-----------------|--------|
| `GET /api/memory/health` | ADSM readiness, Redis ping, backend flags, metrics |
| `GET /api/memory/replay/{snapshot_id}` | Load replayable reasoning snapshot |
| `GET /api/distributed/health` | Includes nested `semantic_memory` block |
| MCP `orion.memory.episode_store` | Persist episode from tools/agents |
| MCP `orion.memory.replay_load` | Load snapshot by id |
| MCP `orion.memory.temporal_neighbors` | Query temporal graph neighbors |
| MCP `orion.memory_retrieve` | Pinecone long-term context (existing) |

### Enable (`.env`)

```bash
# Master switch (default false — opt in)
ORION_SEMANTIC_MEMORY_ENABLED=true

# Recommended with Docker stack
ORION_REDIS_URL=redis://redis:6379/0          # in compose: often auto via backend service
ORION_SEMMEM_REDIS=true
ORION_SEMMEM_PINECONE=true
ORION_SEMMEM_TOKEN_BUDGET=512

# Optional backends
# ORION_SEMMEM_CHROMA=true
# ORION_SEMMEM_NEO4J=true
# ORION_NEO4J_URI=bolt://localhost:7687
# ORION_NEO4J_PASSWORD=...

# Host dev with uvicorn (avoid kafka:9092 DNS errors)
ORION_KAFKA_ENABLED=false
# ORION_KAFKA_BOOTSTRAP=127.0.0.1:9092       # only if Kafka published on host
```

### Host dev note

If you run **`uvicorn` on the host** while `.env` has `ORION_KAFKA_ENABLED=true` and `ORION_KAFKA_BOOTSTRAP=kafka:9092`, you may see **name resolution** errors — use `ORION_KAFKA_ENABLED=false` or `127.0.0.1:9092` (see [Known issues](#16-known-issues)).

---

## 7.0 Databases & storage

Full matrix: **[docker/DATABASES.md](docker/DATABASES.md)** · template: [`.env.example`](.env.example)

| Store | Role | Docker |
|-------|------|--------|
| **Pinecone** | Long-term validated research vectors (cloud) | API key in `.env` |
| **Redis** | ADSM episodes, HGFC novelty quarantine, swarm shared | `orion-redis` :6379 |
| **Neo4j** | Optional durable scientific + temporal graphs | `orion-neo4j` :7474 / :7687 |
| **Kafka** | Distributed workflow / semantic events | `orion-kafka` :9092 |
| **FAISS / Chroma** | Local episode + collision indexes (files) | `orion-backend-data` volume |
| **NetworkX** | In-process HGFC graph (default) | inside backend |

---

## 7.5 Hybrid graph-centric cognition (HGFC)

**Package:** `orion_semantic_cognition/` — **Hybrid Graph-Centric Federated Semantic Memory and Novelty Governance** transforms ORION from vector-only RAG into **graph-native scientific cognition** with **probabilistic novelty governance** and **federated semantic isolation**.

### Problems addressed

| Problem | HGFC mechanism |
|---------|----------------|
| Repeated novelty generation | Fingerprints + collision detection + quarantine |
| Cross-user semantic contamination | Per-user namespaces; generated novelty never ingests shared Pinecone |
| Recursive novelty collapse | Recursive risk scoring + sparse topology exploration |
| Weak vector-only reasoning | NetworkX/Neo4j scientific graph + GraphRAG expansion |
| Swarm state polluting long-term memory | Ephemeral Redis swarm working memory (TTL) |

### Five-layer architecture

```
Layer 1  Vector retrieval     Pinecone / ADSM / FAISS
Layer 2  Graph expansion      papers, concepts, cites, bridges (NetworkX + optional Neo4j)
Layer 3  Novelty governance   fingerprints, collision, originality, quarantine
Layer 4  Temporal evolution   novelty decay, trajectory analytics
Layer 5  Swarm working memory ephemeral Redis (not long-term)
```

### Federated memory realms

| Realm | Shared across users | In shared retrieval index |
|-------|---------------------|---------------------------|
| Private episodic | No | No |
| Shared scientific (validated literature) | Yes | Yes |
| Generated novelty | No (quarantined) | **Never** |
| Swarm working | No (TTL) | No |

**Lifecycle:** Generated → Quarantined → Validated → Selectively integrated (contamination filter blocks direct shared ingest).

### vNext integration

```
retrieve_context (Pinecone)
       ↓
hgfc_augment_memory_context  ← vector + graph + GraphRAG (ranked refs + QIPSR)
       ↓
… gap / novelty …
       ↓
hgfc_govern_gap_novelty  ← fingerprint, collision, quarantine, sparse exploration hints
       ↓
store_research_cycle (validated only; novelty stays quarantined)
```

Requires **`ORION_HGFC_ENABLED=true`**. Falls back to ADSM augment when HGFC is off and `ORION_HGFC_PREFER_OVER_ADSM=true`.

### HTTP & MCP

| Endpoint / tool | Purpose |
|-----------------|--------|
| `GET /api/cognition/health` | HGFC readiness and graph stats |
| `POST /api/cognition/retrieve` | Hybrid vector + graph context |
| `POST /api/cognition/govern-novelty` | Govern gap/novelty text |
| MCP `orion.hgfc.govern_novelty` | Same as govern endpoint |
| MCP `orion.hgfc.hybrid_retrieve` | Hybrid retrieval for agents |

Kafka event: `semantic.memory.novelty.governance` on `orion.semantic.memory.events`.

### Enable (`.env`)

```bash
ORION_HGFC_ENABLED=true
ORION_HGFC_COLLISION_THRESHOLD=0.72
ORION_HGFC_ISOLATE_NOVELTY=true
ORION_HGFC_QUARANTINE_REQUIRED=true
ORION_HGFC_PREFER_OVER_ADSM=true

# Advanced (production)
ORION_HGFC_USE_TRANSFORMERS=true      # sentence-transformers fingerprints
ORION_HGFC_FAISS_COLLISION=true       # fast prior collision index
ORION_HGFC_TELEMETRY=true
ORION_HGFC_INTERDISCIPLINARY=true     # bridge-aware graph expansion
ORION_HGFC_OTEL=true
# Optional Neo4j scientific graph
# ORION_HGFC_NEO4J=true
# ORION_NEO4J_URI=bolt://localhost:7687
```

**Advanced API:** `GET /api/cognition/metrics`, `GET /api/cognition/graph/topology`, `GET /api/cognition/analytics/{user_id}`, `POST /api/cognition/novelty/validate`

Package reference: [`orion_semantic_cognition/README.md`](orion_semantic_cognition/README.md)

## 7.6 Universal core / SaaS-grade governance

**Package:** `orion_saas_governance/` — **universal core-correction** envelope: ontology-native reasoning, benchmark lineage, ontology-constrained graph traversal, pure domain routing, semantic continuity, template/literature firewalls, graceful degradation, deployment realism, and aggregate grading.

**Priority:** mission ontology → ontology lineage → benchmark lineage → modality → semantic continuity → literature → graceful governance → deployment realism → synthesis sophistication.

Wired into `orion_vnext_system.py` after ontology lock, literature, semantic collapse, novelty, plan/report synthesis. HGFC hybrid retrieval uses `ontology_lock` for graph expansion when `ORION_SAAS_GOVERNANCE=true`.

| Endpoint | Purpose |
|----------|---------|
| `GET /api/saas/health` | Governance enabled + architecture summary |
| `GET /api/saas/architecture` | Module list and priority order |
| `POST /api/saas/benchmark/firewall` | Benchmark contamination check |
| `POST /api/saas/literature/harden` | Ontology-native literature filter |
| `POST /api/saas/grade/sample` | Sample dimension scoring |

```bash
ORION_SAAS_GOVERNANCE=true
```

vNext results include `saas_governance` with per-dimension STRONG/WEAK tiers when governance runs.

**Rebuild backend only** (after API changes):

```bash
bash scripts/docker-rebuild-backend.sh
```

If `docker-compose` fails with `Not supported URL scheme http+docker`, do **not** use bare `docker-compose` — your `~/.local` Python breaks compose 1.29. Use the script above or:

```bash
export DOCKER_HOST=unix:///var/run/docker.sock
unset DOCKER_CONTEXT
PYTHONNOUSERSITE=1 docker-compose build backend
PYTHONNOUSERSITE=1 docker-compose up -d backend
```

Works alongside ADSM (`ORION_SEMANTIC_MEMORY_ENABLED=true`) — HGFC governs **generated** novelty; ADSM stores **episodic** workflow state.

## 7.7 Advanced Expansion Layer

**Package:** `orion_expansion/` — self-optimizing orchestration, multimodal science, telemetry, domain swarms, distributed analytics, graph-native GraphRAG, and cloud deployment skeletons.

| Component | Module | vNext hook |
|-----------|--------|------------|
| Self-improving orchestration | `orchestration/adaptive.py` | Mission start — agent selection |
| Multimodal intelligence | `multimodal/pipeline.py` | API `/multimodal/index` |
| Observability | `observability/telemetry.py` | Complete — replay + Kafka events |
| Domain swarms | `domain_swarms/registry.py` | Mission — ontology match (8 domains) |
| Distributed analytics | `analytics/engine.py` | Literature — clustering + trends |
| Graph-native engine | `graph_native/engine.py` | Literature — HGFC GraphRAG |
| Cloud deployment | `deploy/kubernetes`, `deploy/helm`, `deploy/terraform` | Ops / IaC |

```bash
ORION_EXPANSION_ENABLED=true
ORION_EXPANSION_AUTO_ON_VNEXT=true
```

| Endpoint | Purpose |
|----------|---------|
| `GET /api/expansion/health` | Component readiness |
| `GET /api/expansion/architecture` | Seven expansion modules |
| `POST /api/expansion/workflow/start` | Orchestration + domain swarms |
| `POST /api/expansion/literature/analyze` | Analytics + GraphRAG |
| `GET /api/expansion/telemetry/replay/{workflow_id}` | Workflow replay |
| `GET /api/expansion/capabilities` | Optional dependency probe (PyMuPDF, SB3, Dask, OTEL, …) |
| `GET /api/expansion/metrics` | Prometheus scrape endpoint |

**Optional packages** (`requirements-expansion.txt`): `pymupdf`, `docling`, `layoutparser`, `stable-baselines3`, `gymnasium`, `dask`, `opentelemetry-exporter-otlp-proto-grpc`, `prometheus-client`, `torch-geometric`, `ray`, `apache-airflow`.

vNext results include `expansion` with workflow, literature, and complete telemetry payloads.

Package reference: [`orion_expansion/README.md`](orion_expansion/README.md)

---

## 8. Trust, literature, and domain safety

| Mechanism | Purpose |
|-----------|---------|
| **Mission anchor** | Immutable topic; no silent domain rewrites |
| **Forecast vs non-forecast** | PSH / Diebold–Mariano only when task warrants |
| **RL literature gate** | RL requires title-level literature + `rl_confidence` threshold |
| **Agent memory sandbox** | Mission-only context prefix for specialists |
| **Ontology alignment summary** | Metric/dataset/benchmark family cross-check |
| **vSTRICT collapse** | QIPSR branches constrained to ontology registry |
| **Strong / zero-flaw** | Calibrated STRONG-tier governance scores |
| **Execution gate** | Optional halt on thin literature |
| **Contradiction logging** | Debate `CONFIDENCE_JSON` above threshold |

### Literature retrieval

- **Providers:** Semantic Scholar, OpenAlex, arXiv, tier-3 fallbacks
- **Recency:** 5-year window via `year_policy.py`
- **Ranking:** Token overlap, citations, venue tier bonus, reproducibility hints, methodology labels
- **QIPSR methodology:** Embedding clusters replace regex taxonomy when `ORION_QIPSR_METHODOLOGY=true`

---

## 9. Outputs and artifacts

Key fields from `run_orion_vnext()` / `OrionVNextSystem.run()`:

| Key | Meaning |
|-----|---------|
| `topic`, `mission`, `goals`, `constraints` | Mission bundle |
| `ranked_references` | Scored papers with methodology labels |
| `literature_intelligence` | Clusters, similarity matrix, saturation |
| `semantic_collapse` | vSTRICT collapse + governance envelope |
| `semantic_consistency_signal` | QIPSR alignment text for reports |
| `gap_dossier`, `novelty`, `plan`, `evaluation` | Core research artifacts |
| `ontology_alignment_summary` | Symbolic cross-check |
| `rl_gate` | RL justification + confidence |
| `final_report` | Governor-processed manuscript |
| `research_proposal_markdown` | Full structured proposal |
| `structured_synthesis` | Dynamic markdown report |
| `saas_governance` / `universal_core` | Universal dimension grades (ontology, benchmark, routing, continuity, literature, template, deployment, survivability) |
| `distributed.workflow_id` | MCP workflow ID (when distributed on) |
| `memory_context` | Pinecone history + optional ADSM auxiliary block |
| `research_pipeline_warnings` | Alignment, halt, compute-saver warnings |
| `profiling` | Stage timings, API latencies |

---

## 10. HTTP API & frontend

### FastAPI (`api/main.py`)

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

| Route group | Prefix |
|-------------|--------|
| vNext run | `POST /vnext/run` |
| QIPSR | `/semantic/*` |
| Swarm | `/api/swarm/*` |
| Distributed | `/api/distributed/*` |
| Semantic memory (ADSM) | `/api/memory/*` |
| Semantic cognition (HGFC) | `/api/cognition/*` |
| MCP | `/api/mcp` |

OpenAPI docs: http://localhost:8000/docs

### React frontend

```bash
cd frontend && npm install && npm run dev
```

- **Run panel** — topic, constraints, agent mode, start vNext
- **Result tabs** — literature, synthesis, proposal, governor report, profiling
- **Swarm panel** — health, clusters, advantages, start workflow
- **Distributed panel** — MCP health, distributed bus status

Production build served by nginx in Docker on **port 5173**.

---

## 11. Streamlit (legacy UI)

```bash
streamlit run app.py
```

- Form: topic, constraints, goals, strict lock, agent mode
- Calls `run_orion_vnext` with asyncio
- Tabs: executive summary, literature, synthesis, runtime, benchmarks, council, publication

Still supported; **React + Docker** is the recommended path for swarm/MCP visibility.

---

## 12. Project structure

```text
orion/
├── api/                          # FastAPI — vNext, semantic, swarm, distributed, MCP
├── frontend/                     # React UI (SwarmPanel, DistributedPanel, ResultTabs)
├── semantic_engine/              # QIPSR package → semantic_engine/README.md
├── orion_distributed_core/       # MCP, Kafka, swarm → orion_distributed_core/README.md
├── orion_semantic_memory/        # ADSM — episodic, temporal graph, replay, compression
├── orion_semantic_cognition/     # HGFC — graph cognition, novelty governance, hybrid retrieval
├── memmory/vector_store.py       # Pinecone long-term research cycles
├── orion_vnext_system.py         # ORION vNext async pipeline
├── vstrict_lite.py               # Controlled semantic collapse + ontology registry
├── strong_scoring_governance.py  # STRONG-tier envelope
├── zero_flaw_governance.py         # 10/10 zero-flaw envelope
├── precision_stabilization.py    # Mission-native ontology
├── benchmark_lineage.py            # Modality-native benchmark cards
├── literature_intelligence_engine.py
├── agents/
│   ├── quantum_nlp_service.py    # QIPSR pipeline entry
│   ├── coordinator_agent.py      # LangGraph legacy
│   ├── scientific_intelligence.py
│   ├── vnext_agents.py
│   └── powerful/
├── integrations/literature/      # OpenAlex, S2, arXiv, orchestrator
├── report/                       # proposal, dynamic report, governor
├── docker/                       # Backend + frontend Dockerfiles, nginx
├── scripts/
│   ├── docker-up.sh              # Start full stack
│   ├── docker-restart-frontend.sh
│   └── docker-fix-frontend-404.sh
├── docker-compose.yml
├── tests/                        # 12+ unit test modules
├── app.py                        # Streamlit UI
└── README.md                     # This file
```

---

## 13. Environment variables

**Never commit real API keys.** Use a local `.env` (gitignored).

### Core APIs

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Google Gemini (required for reports) |
| `SEMANTIC_SCHOLAR_API_KEY` | Semantic Scholar (optional, improves rate limits) |
| `PINECONE_API_KEY` | Vector memory (optional) |

### QIPSR

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_QIPSR_ENABLED` | `true` | Use QIPSR in vNext |
| `ORION_QIPSR_POWER_MODE` | `true` | Power path (MiniLM + PennyLane) |
| `ORION_QIPSR_FAST_MODE` | `true` | Fast path for hot pipeline |
| `ORION_QIPSR_METHODOLOGY` | `true` | Embedding-based literature clustering |
| `ORION_QIPSR_SKIP_QUANTUM_LLM_AGENT` | `false` | Skip Gemini quantum_nlp agent |

### Governance

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_VSTRICT_LITE` | `true` | Controlled semantic collapse |
| `ORION_STRONG_SCORING` | `true` | STRONG-tier governance |
| `ORION_ZERO_FLAWR` | `true` | Zero-flaw 10/10 targets |
| `ORION_HALT_ON_SEMANTIC_INSTABILITY` | `true` | Halt on instability (often `false` in dev) |
| `ORION_HALT_ON_VALIDATOR_MISMATCH` | `true` | Halt on validator mismatch |

### Swarm & distributed

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_DISTRIBUTED_ENABLED` | `true` | MCP + events |
| `ORION_KAFKA_ENABLED` | `false` | Real Kafka (Docker: `true`) |
| `ORION_SWARM_ENABLED` | `true` | Swarm coordinator |
| `ORION_SWARM_AUTO_ON_VNEXT` | `false` | Auto swarm in vNext |

### Distributed semantic memory (ADSM)

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_SEMANTIC_MEMORY_ENABLED` | `false` | Master ADSM switch |
| `ORION_SEMMEM_REDIS` | `true` | Redis episodic index + swarm shared state |
| `ORION_SEMMEM_PINECONE` | `true` | Upsert L1 episode vectors to Pinecone |
| `ORION_SEMMEM_FAISS` | `true` | Local FAISS episode shard |
| `ORION_SEMMEM_CHROMA` | `false` | Chroma persistent L1 layer |
| `ORION_SEMMEM_NEO4J` | `false` | Neo4j temporal graph edges |
| `ORION_SEMMEM_TOKEN_BUDGET` | `512` | Auxiliary context token budget |
| `ORION_SEMMEM_MAX_RETRIES` | `3` | Redis I/O retries |
| `ORION_REDIS_URL` | — | Redis URL (required for full ADSM features) |

### Literature & gates

| Variable | Description |
|----------|-------------|
| `ORION_VNEXT_LITERATURE_BUNDLE_K` | Bundle size |
| `ORION_LITERATURE_MIN_RANKED` | Min ranked refs |
| `ORION_RL_CONFIDENCE_MIN` | RL confidence threshold |
| `ORION_GATE_MIN_REFS` | Execution gate min refs |
| `ORION_HALT_ON_GATE_FAILURE` | Halt synthesis on thin literature |

See `.env.example` and module defaults for the full list.

---

## 14. Setup and run

### Dependencies

```bash
pip install -r requirements.txt
```

For the React UI:

```bash
cd frontend && npm install
```

### Option A — Docker (recommended)

```bash
cp .env.example .env   # configure keys
bash scripts/docker-up.sh
# UI: http://localhost:5173  |  API: http://localhost:8000
```

### Option B — Local dev

```bash
# Terminal 1 — backend
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — frontend
cd frontend && npm run dev
```

### Option C — Streamlit

```bash
streamlit run app.py
```

### Option D — Legacy LangGraph

```bash
python main.py
python run_test.py
```

### View logs (Docker)

```bash
docker logs -f orion-backend
docker logs -f orion-frontend
docker logs -f orion-kafka
```

### Fix frontend asset 404

```bash
bash scripts/docker-fix-frontend-404.sh
# Then hard-refresh browser (Ctrl+Shift+R)
```

---

## 15. Tests

```bash
cd orion && PYTHONPATH=. python3 -m unittest discover -s tests -v
```

| Test module | Coverage |
|-------------|----------|
| `test_semantic_engine.py` | QIPSR core |
| `test_literature_methodology_qipsr.py` | Paper clustering |
| `test_vstrict_lite.py` | Ontology lock, collapse |
| `test_strong_scoring_governance.py` | Strong-tier engines |
| `test_zero_flaw_governance.py` | Zero-flaw engines |
| `test_precision_stabilization.py` | Mission-native routing |
| `test_swarm_intelligence.py` | Swarm coordinator, voting |
| `test_orion_distributed_core.py` | MCP, Kafka bus |
| `test_semantic_memory_engine.py` | ADSM compression, layers, propagation |
| `test_semantic_cognition.py` | HGFC fingerprints, governance, graph ingest, federation |
| `test_literature_intelligence_engine.py` | Literature credibility |

---

## 16. Known issues

- **`google-generativeai`** deprecation — migrate to `google.genai` in a future release.
- **Transformers version** — pin compatible with `sentence-transformers` in production.
- **`langgraph`** required only for legacy LangGraph coordinator (`main.py`).
- **`memmory/`** directory name is intentional for import compatibility.
- **docker-compose 1.29** — use `scripts/docker-up.sh` (sets `DOCKER_HOST`, avoids recreate `ContainerConfig` bug).
- **Frontend stale assets** — run `docker-fix-frontend-404.sh` + hard refresh if `index-*.js` 404.
- External API rate limits (S2, OpenAlex, Pinecone) affect literature richness; warnings surface in UI.
- **Kafka on host dev:** `ORION_KAFKA_BOOTSTRAP=kafka:9092` only resolves inside Docker; for local `uvicorn` use `ORION_KAFKA_ENABLED=false` or `127.0.0.1:9092`.
- **ADSM:** Off by default (`ORION_SEMANTIC_MEMORY_ENABLED=false`); enable explicitly and set `ORION_REDIS_URL` for episodic/replay features.

---

## 17. Security

- **`.env` is gitignored** — never commit API keys, webhook secrets, or Pinecone keys.
- Rotate any key exposed in chat logs or accidental commits.

---

## 18. License

See **[LICENSE](LICENSE)** in the repository root.

---

## Additional documentation

| Document | Contents |
|----------|----------|
| [semantic_engine/README.md](semantic_engine/README.md) | QIPSR architecture, API, collapse integration, env vars, tests |
| [orion_distributed_core/README.md](orion_distributed_core/README.md) | MCP, Kafka, swarm, distributed API |

When in doubt, trust the code paths in `orion_vnext_system.py`, `semantic_engine/`, `vstrict_lite.py`, `strong_scoring_governance.py`, and `zero_flaw_governance.py`.
