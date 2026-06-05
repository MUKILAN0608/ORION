# ORION — Full Working Workflow

End-to-end guide: how the system runs from user input to stored research output.

**Diagram:** [`orion-full-workflow-diagram.png`](../architecture/orion-full-workflow-diagram.png)  
**Architecture (SVG):** [`ORION_ARCHITECTURE.svg`](../architecture/ORION_ARCHITECTURE.svg)  
**Methodology only:** [`orion-methodology-diagram.png`](../methodology/orion-methodology-diagram.png)

---

## 1. How to run the full stack

```bash
cd /home/ammukilan06/orion
cp .env.example .env   # if needed — fill PINECONE, GEMINI, etc.
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# Full stack (Kafka + Redis + API + UI)
bash scripts/start_orion_web.sh
```

| Service | URL |
|---------|-----|
| API health | http://127.0.0.1:8000/health |
| UI (dev) | http://127.0.0.1:5173 |
| Kafka UI | http://127.0.0.1:8080 (if Docker infra up) |

**Fast UI-only dev** (no Kafka):

```bash
export ORION_LOCAL_DEV_FAST=1
bash scripts/start_orion_web.sh
```

**Run one pipeline from CLI:**

```bash
export PYTHONPATH=/home/ammukilan06/orion
.venv/bin/python -c "
import asyncio
from orion_vnext_system import run_orion_vnext
r = asyncio.run(run_orion_vnext('Your research topic here', strict_domain_lock=True))
print(r.get('final_report','')[:2000])
"
```

**Run via API:**

```bash
curl -s -X POST http://127.0.0.1:8000/api/vnext/run \
  -H 'Content-Type: application/json' \
  -d '{"topic":"Maritime autonomous navigation in congested fairways","strict_domain_lock":true}'
```

---

## 2. Full request path (user → output)

```mermaid
flowchart TB
    U[User: topic + constraints] --> UI[React Orion X UI]
    UI --> API[FastAPI POST /api/vnext/run]
    API --> BOOT[startup_distributed: Kafka MCP optional]
    API --> VN[orion_vnext_system.run_orion_vnext]
    VN --> OUT[JSON: report, refs, gap, plan, methodology_blueprint]
    OUT --> UI
    VN --> MEM[memory_store stage 12 → Pinecone/Redis]
    VN --> KAFKA[Kafka semantic events optional]
```

---

## 3. Twelve-stage operational pipeline (what actually runs)

Each stage is logged (`orion_stage_logging.py`) and recorded in **execution lineage**.

| # | Key | What happens |
|---|-----|----------------|
| 1 | `mission_and_routing` | Failure memory check (Phase 0), ontology lock, domain registry, immutable graph, phase ledger init (Phases 1–11 gates) |
| 2 | `memory_web_quantum` | Memory retrieve, multi-provider literature, corpus stabilize, QIPSR session prime, evidence bundle |
| 3 | `core_semantic_graph_agents` | Web/citation signals, semantic & graph specialist agents |
| 4 | `goal_and_literature` | Goal agent, literature digest (may reuse stage 2) |
| 5 | `gap_and_novelty` | Gap dossier, novelty assessment, HGFC governance optional |
| 6 | `domain_experts` | Routed specialists (`agents/powerful/*`) |
| 7 | `fusion_and_hypotheses` | Cross-domain fusion, hypotheses |
| 8 | `plan_evaluate_reflect` | Planner, evaluation, reflection; **methodology blueprint** (Phase 14) |
| 9 | `integrity_and_hallucination` | Integrity swarm / council (skippable in fast mode) |
| 10 | `report_and_governor` | Gemini report, benchmark governor, validator audits (Phases 15–18) |
| 11 | `publication_agents` | Publication/impact agents (optional, power mode) |
| 12 | `memory_store` | `store_research_cycle` → L0/L1; profiling attached to API payload |

---

## 4. Eighteen-phase validator contract (fail-closed gates)

Must complete **Phases 0–11** before literature fetch (Phase 12).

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

Source: `config/orion_x_scientific_execution_core.py` → `EXECUTION_PHASES`

---

## 5. Component map (what each layer does during a run)

| Component | Package / path | Role in run |
|-----------|----------------|-------------|
| **API** | `api/main.py` | HTTP entry, CORS, static UI, router mount |
| **vNext** | `orion_vnext_system.py` | `OrionVNextSystem.run()` orchestrates all stages |
| **Agents** | `agents/*` | Goal, gap, lit, planner, eval, reflection, 40+ domain experts |
| **Literature** | `integrations/literature/` | arXiv, OpenAlex, SS, ranking, deep intelligence |
| **QIPSR** | `semantic_engine/`, `agents/quantum_nlp_service.py` | Embeddings, methodology clusters, uncertainty |
| **HGFC** | `orion_semantic_cognition/` | Hybrid retrieve, novelty tiers, graph |
| **Memory** | `orion_memory/`, `memmory/vector_store.py` | L0–L4 retrieve/store |
| **Governance** | `config/orion_x_*` | Domain lock, firewalls, report quality |
| **Gemini** | `gemini_client.py` | Report synthesis & deep lit review |
| **Distributed** | `orion_distributed_core/` | Kafka events, MCP tools, WebSocket stream |
| **Expansion** | `orion_expansion/` | Optional RL orchestration, multimodal, OTEL |
| **Frontend** | `frontend/src/orion-x/` | Workspace UI, export, graphs |

---

## 6. Outputs you get after a successful run

| Field | Description |
|-------|-------------|
| `final_report` / `research_proposal_markdown` | Main scientific report |
| `gap_dossier` | Evidence-grounded research gap |
| `plan` | Technical methodology & experimental design |
| `methodology_blueprint` | Structured steps, evaluation checks, deployment touchpoints |
| `ranked_references` | Literature with metadata |
| `research_gap_contract` | Locked gap statement |
| `ontology_lock` | Domain family, registry key, forbidden terms |
| `phase_ledger` | Per-phase completion audit |
| `execution_lineage` | Publication-safe stage summary |
| `profiling.stage_seconds` | Timing per stage |
| `distributed.workflow_id` | If distributed mode on |

---

## 7. Environment flags (full vs fast)

| Flag | Effect |
|------|--------|
| `ORION_DISTRIBUTED_ENABLED=true` | MCP + event bus on startup |
| `ORION_KAFKA_ENABLED=true` | Real Kafka (needs Docker) |
| `ORION_LOCAL_DEV_FAST=1` | Skip Kafka/distributed |
| `ORION_MAX_POWER_MODE=true` | Deep agents, long runs |
| `ORION_REPORT_FAST_PATH=true` | Faster report, fewer refinement loops |
| `ORION_X_STRICT=true` | Full governance + 18-phase core |
| `ORION_SEMMEM_REDIS=true` | Redis episodic memory |
| `PINECONE_API_KEY` | Required for L0 long-term memory |

See `.env.example` for the full list.

---

## 8. Health checks

```bash
curl -s http://127.0.0.1:8000/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/memory/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/cognition/health | python3 -m json.tool
curl -s http://127.0.0.1:8000/api/distributed/health | python3 -m json.tool
```

---

## 9. Paper / documentation cross-links

| Doc | Use |
|-----|-----|
| [methodology/METHODOLOGY.md](../methodology/METHODOLOGY.md) | Full journal-grade methods |
| [methodology/PAPER_METHODOLOGY.md](../methodology/PAPER_METHODOLOGY.md) | Paste-ready Section 3 + captions |
| [architecture/ORION_SYSTEM_DIAGRAM.md](../architecture/ORION_SYSTEM_DIAGRAM.md) | Mermaid architecture |
| [methodology/ORION_METHODOLOGY_DIAGRAM.md](../methodology/ORION_METHODOLOGY_DIAGRAM.md) | Mermaid methodology only |
