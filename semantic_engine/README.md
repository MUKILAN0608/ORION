# ORION QIPSR — Quantum-Inspired Probabilistic Semantic Reasoning

## Scientific scope (required reading)

This engine implements **quantum-inspired probabilistic semantic modeling** for uncertainty-aware reasoning. It explicitly does **not** claim:

- physical quantum cognition  
- quantum consciousness  
- true quantum computation on hardware qubits  
- qubit-based AGI  

PennyLane is used only for **variational probabilistic encoding** and uncertainty transforms when enabled—not as evidence of quantum brain processes.

## Representation

Semantic superposition:

\[
|\psi\rangle = \sum_i \alpha_i |s_i\rangle, \quad P(s_i) = \frac{|\alpha_i|^2}{\sum_j |\alpha_j|^2}
\]

Core types: `SemanticState`, `SemanticHypothesis` (`semantic_engine/core/representation.py`).

## Architecture

| Module | Purpose |
|--------|---------|
| `core/` | Hypotheses, propagation, pruning |
| `pennylane_ops/` | Variational encode, uncertainty measure, projection |
| `dependency/` | NetworkX graphs, influence propagation |
| `convergence/` | Confidence-aware selection |
| `topology/` | UMAP/PCA/hyperbolic layout, traversal |
| `retrieval/` | \(R(d)=\sum_i P(q_i)\,\mathrm{sim}(q_i,d)\), FAISS optional |
| `langgraph/` | Async LangGraph nodes + compiled graph |
| `telemetry/` | OpenTelemetry spans, visualization bundles |
| `engine.py` | `ProbabilisticSemanticEngine` orchestrator |

## API (FastAPI)

Mounted at `/semantic/*` on the ORION API:

- `POST /semantic/analyze` — full multi-hypothesis analysis  
- `POST /semantic/retrieve` — probabilistic document ranking  
- `POST /semantic/topology` — neighborhood traversal + layout  
- `POST /semantic/uncertainty` — entropy / uncertainty metrics  
- `POST /semantic/dependencies` — dependency graph + influence  
- `POST /semantic/analyze/stream` — NDJSON streaming  

## Environment

| Variable | Default | Description |
|----------|---------|-------------|
| `ORION_QIPSR_ENABLED` | `true` | Use QIPSR in `analyze_quantum_semantics` |
| `ORION_QIPSR_FAST_MODE` | `true` | Batched fast path (vNext + API); skips UMAP on hot path |
| `ORION_QIPSR_SKIP_UMAP` | `true` | Use PCA/hyperbolic layout instead of UMAP |
| `ORION_QIPSR_EMBED_CACHE` | `true` | LRU cache for text embeddings |
| `ORION_QIPSR_METRICS_CACHE` | `true` | Cache vNext alignment metrics (TTL 300s) |
| `ORION_QIPSR_FAST_MAX_HYPOTHESES` | `4` | Hypothesis cap in fast mode |
| `ORION_QIPSR_FAST_MAX_CONTEXT_CHARS` | `2500` | Trim context for speed |
| `ORION_QIPSR_MAX_HYPOTHESES` | `8` | Cap superposition size (full mode) |
| `ORION_QIPSR_SEED` | `42` | Reproducible stochastic components |
| `ORION_QIPSR_USE_PENNYLANE` | `true` | Variational PennyLane encode (full API analyze only) |
| `ORION_QIPSR_USE_GPU` | `false` | Torch CUDA if available |
| `ORION_QIPSR_OTEL` | `false` | OpenTelemetry tracing |

### Performance tiers

| Mode | Env | Quality | Typical time |
|------|-----|---------|----------------|
| **Power** (default) | `ORION_QIPSR_POWER_MODE=true` | MiniLM + 5 hypotheses + PennyLane + rich brief | **0.3–2 s** cold, **&lt;0.1 s** cached |
| Fast | `POWER_MODE=false`, `ULTRA_FAST=false` | Batched transformers | ~0.1–1 s |
| Ultra | `ORION_QIPSR_ULTRA_FAST=true` | Hash only (emergency) | &lt;0.05 s |

Power mode uses proper quantum NLP: real embeddings, multi-hypothesis QIPSR, PennyLane blend, and a rich `quantum_nlp` brief (no full Gemini unless `ORION_QIPSR_QUANTUM_GEMINI_ENHANCE=true`).

Keep **`ORION_USE_PROCESS_POOL=false`** and **`ORION_QIPSR_PRELOAD_EMBEDDINGS=true`**.

## LangGraph

```python
from semantic_engine.langgraph import run_qipsr_graph

result = await run_qipsr_graph(
    query="flood forecasting with transformers",
    context="urban hydrology",
    documents=[{"id": "1", "text": "..."}],
)
```

## Where quantum NLP is used in ORION

| Location | What runs | Fast path |
|----------|-----------|-----------|
| **`orion_vnext_system.py`** (step `memory_web_quantum`) | `run_quantum_semantics` → alignment, warnings, compute-saver | Yes — ultra QIPSR |
| **`orion_vnext_system.py`** (step `core_semantic_graph_agents`) | QIPSR brief + semantic/graph specialists | Skips `quantum_nlp` Gemini when `ORION_QIPSR_SKIP_QUANTUM_LLM_AGENT=true` |
| **`agents/coordinator_agent.py`** | `node_vnext_intelligence` + linear fallback | Same — QIPSR prefix, no `quantum_nlp` LLM |
| **`agents/vnext_agents.run_specialist_brief`** | If agent is Quantum NLP | Returns QIPSR brief instantly (safety net) |
| **`agents/quantum_nlp_impl`** | Low-level scorer | `ultra_fast` → `fast_path` → PennyLane fallback |
| **`api/semantic/*`** | Full QIPSR HTTP API | `fast_analyze` when `ORION_QIPSR_FAST_MODE=true` |
| **`semantic_engine/langgraph`** | Optional graph pipeline | Uses engine fast path |
| **Reports** (`dynamic_vnext_report`, `research_proposal_format`) | Displays `semantic_consistency_signal` text only | N/A (no compute) |
| **`app.py` Streamlit** | Shows diagnostics from result dict | N/A |

**Single entry point for pipelines:** `agents/quantum_nlp_service.py`

## ORION vNext integration

`run_quantum_semantics()` → `analyze_quantum_semantics()` with ultra-fast QIPSR by default.

### vSTRICT-LITE (governance + QIPSR collapse)

When `ORION_VSTRICT_LITE=true`, QIPSR output feeds **controlled semantic collapse** in `vstrict_lite.py`:

`semantic_superposition` (hypothesis branches) → `ontology_filter` → `confidence_weighting` → `semantic_decoherence` → `ontology_collapse` → constrained plan/report generation.

Preventive gate runs **before** specialist synthesis (`validate → constrain → generate`). Low-confidence branches decay via `ORION_SEMANTIC_COLLAPSE_MIN_CONF`.

### Literature methodology (QIPSR, not hardcoded)

When `ORION_QIPSR_METHODOLOGY=true` (default), `semantic_engine/literature_methodology_qipsr.py`:

- Embeds each paper (title + abstract)
- Clusters by semantic similarity (k-means on embeddings)
- Labels clusters via emergent keyphrases + QIPSR collapse
- Groups literature for gap/novelty agents (`find_gap_quantum`, `evaluate_novelty_quantum`)

Disable with `ORION_QIPSR_METHODOLOGY=false` to fall back to regex-based `evidence_intelligence` labels.

## Tests

```bash
cd orion && PYTHONPATH=. python3 -m unittest tests.test_semantic_engine -v
```

## Performance & safety

- Hypothesis cap + pruning prevent combinatorial explosion  
- CPU-first execution; GPU optional via PyTorch  
- Deterministic tests disable PennyLane and fix seed  
- Serializable `SemanticState.to_dict()` for LangGraph / API payloads  
