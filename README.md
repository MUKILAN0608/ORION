# ORION — Autonomous Scientific Research Intelligence

ORION is an **agentic research system** that combines multi-agent reasoning, literature retrieval from multiple providers, semantic and graph-style signals, gap and novelty analysis, experimental planning, evaluation, integrity checks, and **publication-oriented** report synthesis. The codebase includes both a **legacy LangGraph coordinator** and a **primary ORION vNext** async pipeline used by the Streamlit UI and recommended for end-to-end runs.

This README describes **what is implemented today**, how the pieces fit together, and how to run and configure the system.

**Repository:** [github.com/MUKILAN0608/orion](https://github.com/MUKILAN0608/orion)

```bash
git clone https://github.com/MUKILAN0608/orion.git
cd orion
```

---

## Table of contents

1. [What is implemented (current state)](#1-what-is-implemented-current-state)
2. [Architecture: two execution paths](#2-architecture-two-execution-paths)
3. [ORION vNext pipeline (detailed)](#3-orion-vnext-pipeline-detailed)
4. [Trust, governance, and domain safety](#4-trust-governance-and-domain-safety)
5. [Literature retrieval and ranking](#5-literature-retrieval-and-ranking)
6. [Outputs and artifacts](#6-outputs-and-artifacts)
7. [Agents and specialists](#7-agents-and-specialists)
8. [Reports, guardrails, and consistency](#8-reports-guardrails-and-consistency)
9. [Streamlit application](#9-streamlit-application)
10. [Memory (Pinecone)](#10-memory-pinecone)
11. [HTTP server and n8n](#11-http-server-and-n8n)
12. [Project structure](#12-project-structure)
13. [Environment variables](#13-environment-variables-reference)
14. [Setup and run commands](#14-setup-and-run-commands)
15. [Known issues and compatibility](#15-known-issues-and-compatibility)
16. [Security](#16-security)
17. [License](#17-license)

---

## 1. What is implemented (current state)

### Fully implemented

| Area | Description |
|------|-------------|
| **ORION vNext async pipeline** | `OrionVNextSystem.run()` in `orion_vnext_system.py`: mission, routing, parallel literature bundle, ranked references, literature intelligence, benchmark intelligence, failure diagnostics, semantic/graph agents, optional debate consensus, goal + literature, gap + novelty, domain experts, fusion + hypotheses, **task-aware** planner plan, evaluation, reflection, integrity + hallucination + scientific council, optional execution halt, Gemini **final report** + governor + self-critique, publication agents, Pinecone store, rich return dict. |
| **Streamlit UI** | `app.py` drives runs via `run_orion_vnext()`; displays mission, literature tables, **research proposal**, dynamic synthesis, governor report, runtime, benchmarks, diagnostics, council, publication fields, constraints, recency policy. **No static demo metrics**; visuals bind to real `result` fields. |
| **Research proposal format** | `report/research_proposal_format.py`: `build_research_proposal_markdown()` assembles an **NSF/ERC-style** proposal (admin summary, gap, methods, ranked refs, ontology checks, RL gate, integrity/council, risks, work plan, **execution gate checklist**, attached `final_report`). `research_proposal_section_index()` for programmatic section lists. |
| **Dynamic synthesis document** | `report/dynamic_vnext_report.py`: `build_dynamic_vnext_report()` builds markdown from pipeline outputs only; embeds **§7** full proposal (or builds it if missing). |
| **Strict mode and mission anchor** | `orion_strict_mode.py`: `mission_anchor_block`, `task_invokes_canonical_forecast_math`, conditional **PSH / forecast math** vs **task-native formalism**, `strict_mode_block`, `canonical_math_block(forecasting=...)`. |
| **Scientific intelligence** | `agents/scientific_intelligence.py`: token overlap + citation ranking, **domain purity** (flood vs air cross-block), **venue tier bonuses** (ACL, EMNLP, NeurIPS, ICML, ICLR, etc.), reproducibility hints in titles, relaxed ranking fallback, **fine-grained methodology** labels from titles, literature intelligence JSON (clusters, similarity matrix, saturation), benchmark baselines by topic, failure diagnostics (NLP vs earth-system branches), novelty validation text, **`build_ontology_alignment_summary`**, **`apply_rl_literature_gate`** with **`rl_confidence`** and env thresholds. |
| **Planner (task-native)** | `agents/planner_agent.py`: `create_plan(gap, topic)` uses mission blob + **forecasting vs non-forecast** branches; **PSH / Diebold–Mariano / Beijing triplets** only when the task signals warrant; `_enforce_plan_quality` gated completion blocks. |
| **Report generator (forecast isolation)** | `report/report_generator.py`: imports `task_invokes_canonical_forecast_math`; **Section 4 math** and release-gate rules adapt to forecast vs non-forecast; `_remove_incompatible_metric_lines` only in forecast context; global audit PSH pointer only when applicable; `_enforce_canonical_definitions_once` takes topic. |
| **Literature integration** | `integrations/literature/`: orchestrator (OpenAlex, Semantic Scholar, arXiv, tier-3), **5-year recency** policy (`year_policy.py`), S2 headers/ratelimit/403-without-key retry patterns, OpenAlex mailto expansion, paper store / cache hooks. |
| **vNext specialist registry** | `agents/vnext_agents.py`: domain experts, scientific_critic, reproducibility_auditor, benchmark_validator, scientific_reviewer, hallucination_prevention, etc.; `run_specialist_brief` for hybrid mode. |
| **Contradiction logging** | `scientific_memory_ledger.py` + debate `CONFIDENCE_JSON` parsing in vNext. |
| **Gemini client** | `gemini_client.py` centralized generation. |
| **Research guardrails** | `research_guardrails.py` + report release gate / repairs (used by strict report path). |
| **Legacy LangGraph pipeline** | `agents/coordinator_agent.py` `run_research_pipeline` with vNext intelligence node, goal, literature, gap, planner, evaluation, reflection, report; still used by `main.py` and `run_test.py`. |

### Partially overlapping / dual stack

- **`main.py`** / **`run_without_n8n.py`**: classic coordinator path (not the same return shape as vNext).
- **Powerful domain agents** under `agents/powerful/`: used when `agent_mode="powerful"` in vNext specialist routing.

---

## 2. Architecture: two execution paths

### Path A — ORION vNext (recommended)

- **Entry:** `streamlit run app.py` → `run_orion_vnext(...)` in `orion_vnext_system.py`.
- **Core:** `OrionVNextSystem.run()` returns a **single JSON-serializable dict** with literature, intelligence, plan, reports, warnings, profiling, **`research_proposal_markdown`**, **`ontology_alignment_summary`**, **`rl_gate`**, optional **`execution_gate_halted`**, etc.

### Path B — LangGraph coordinator (legacy / tests)

- **Entry:** `python main.py`, `run_test.py` → `run_research_pipeline(topic)` in `agents/coordinator_agent.py`.
- **Output:** Primarily **final report** string from the graph; different shape than vNext dict.

For **documentation of current product behavior**, treat **Path A** as canonical.

---

## 3. ORION vNext pipeline (detailed)

High-level order inside `OrionVNextSystem.run()`:

1. **Mission and routing** — Mission text, domain requirements, combined constraints profile, task decomposition, routed domain agents, **`detect_rl_necessity`**, domain relevance filter.
2. **Memory and web** — Vector retrieve (optional cache), Semantic Scholar brief, **parallel** evidence bundle + merged display references.
3. **Ranking and intelligence** — `rank_literature_relevance` (strict → relaxed if below `ORION_LITERATURE_MIN_RANKED`), **`apply_rl_literature_gate`** (literature-justified RL + confidence), `build_literature_intelligence`, `build_benchmark_intelligence`, `build_failure_diagnostics`.
4. **Semantic layer** — `analyze_quantum_semantics`, alignment warnings, core + semantic + graph specialists, **debate/consensus** (or **compute-saver skip** when alignment high).
5. **Goal and literature summary** — `understand_goal`, `fetch_and_summarize`.
6. **Gap and novelty** — `find_gap`, `evaluate_novelty`, `validate_novelty_strength`.
7. **Domain experts and fusion** — Specialist briefs, interdisciplinary fusion, hypotheses.
8. **Plan, evaluate, reflect** — `create_plan(planner_input, topic)`, **`_sanitize_forced_rl`**, `evaluate_detailed`, `reflect`, **`build_ontology_alignment_summary`**.
9. **Integrity stack** — research_integrity, consistency_validation, hallucination_prevention, scientific_critic + reproducibility_auditor + benchmark_validator + scientific_reviewer.
10. **Execution gate** — Optional **`ORION_HALT_ON_GATE_FAILURE`** to skip heavy narrative synthesis when ranked refs below threshold; else **`_execution_gate_goal_prefix`** prepended to goal for `generate_report`.
11. **Report** — `generate_report` → `run_final_research_governor` → optional Gemini self-critique revision.
12. **Publication agents** — publication_readiness, scopus_recommendation, research_impact (skipped when synthesis halted).
13. **Store and return** — `store_research_cycle`, profiling, **`build_research_proposal_markdown`** on final payload.

`run_orion_vnext()` wraps `OrionVNextSystem.run()`, adds **`executive_summary`** via Gemini on the result, and attaches **`structured_synthesis`** = `build_dynamic_vnext_report(result)`.

---

## 4. Trust, governance, and domain safety

| Mechanism | Where | Purpose |
|-----------|--------|---------|
| **Mission anchor** | `orion_strict_mode.py` | Immutable topic; forbids silent domain rewrites and generic RL/forecast templates unless justified. |
| **Forecast vs non-forecast** | `task_invokes_canonical_forecast_math`, planner, report_generator | Avoids **PSH, Diebold–Mariano, horizon-only** scaffolding on NLP and general tasks. |
| **RL literature gate + confidence** | `apply_rl_literature_gate`, `_sanitize_forced_rl` | RL requires **title-level literature support** and **`rl_confidence` ≥ `ORION_RL_CONFIDENCE_MIN`**; plan text stripped of PPO-style contamination when RL off. |
| **Agent memory sandbox** | `_sandbox_context` in `orion_vnext_system.py` | Prefixes specialist context with mission-only rules (`ORION_AGENT_MEMORY_SANDBOX`). |
| **Ontology alignment summary** | `build_ontology_alignment_summary` | Catches obvious **metric/dataset/benchmark family** mismatches between topic, plan, and top refs. |
| **Execution gate** | `_halt_final_synthesis`, `_execution_gate_goal_prefix`, proposal checklist | Optional **halt** on low literature; proposal includes **checkbox-style** gate. |
| **Contradiction risk** | Debate synthesis `CONFIDENCE_JSON` | Logged when above `ORION_CONTRADICTION_LOG_THRESHOLD`. |

---

## 5. Literature retrieval and ranking

- **Orchestrator:** `integrations/literature/orchestrator.py` — parallel providers, bundle size controlled by env (e.g. `ORION_VNEXT_LITERATURE_BUNDLE_K`).
- **Providers:** Semantic Scholar, OpenAlex, arXiv, tier-3 fallbacks; see `providers_*.py`.
- **Recency:** `integrations/literature/year_policy.py` — default **last N years** window (`min_publication_year`, `literature_year_window()` surfaced in API/UI results).
- **Ranking:** Overlap with topic tokens, log citation score, benchmark/SOTA keywords, **venue tier bonus**, **reproducibility title bonus**, unknown-venue penalty when citations are low; methodology label per paper from **`_infer_methodology`**.

Semantic Scholar behavior (403, API key, cooldowns) is tuned in `integrations/literature/providers_semantic_scholar.py` and related modules — see env vars in [§13](#13-environment-variables-reference).

---

## 6. Outputs and artifacts

From **`run_orion_vnext`** / **`OrionVNextSystem.run()`** return dict (non-exhaustive):

| Key | Meaning |
|-----|--------|
| `topic`, `mission`, `goals`, `constraints` | User-facing mission bundle. |
| `ranked_references` | Scored papers with `relevance_score`, `methodology`, etc. |
| `literature_intelligence` | Distributions, clusters, similarity matrix, saturation, failure modes. |
| `benchmark_intelligence` | Mandatory baselines + risks (topic-conditioned). |
| `gap_dossier`, `novelty`, `plan`, `evaluation`, `reflection` | Core research artifacts. |
| `ontology_alignment_summary` | Textual symbolic cross-check. |
| `rl_gate` | Includes `rl_required`, `literature_justified`, `rl_confidence`, anchors, explanation. |
| `final_report` | Governor-processed long-form manuscript markdown. |
| `research_proposal_markdown` | **Full structured proposal** (same schema as in dynamic report §7). |
| `structured_synthesis` | Added by `run_orion_vnext`: full dynamic markdown report. |
| `research_pipeline_warnings` | Strings (alignment low, compute saver, halt, etc.). |
| `execution_gate_halted` | Boolean when narrative synthesis was skipped by gate. |
| `profiling` | Stage timings, API latencies, memory/CPU snapshots where available. |

---

## 7. Agents and specialists

- **Classic agents:** `goal_agent`, `literature_agent`, `gap_agent`, `planner_agent`, `evaluation_agent`, `reflection_agent` (see `agents/`).
- **vNext registry:** `agents/vnext_agents.py` — dozens of specialist IDs (web_intelligence, citation_analysis, scientific_critic, …); hybrid mode uses **`run_specialist_brief`** + Gemini.
- **Normal / powerful modes:** `agent_mode` in `run_orion_vnext` selects `normal` (thin wrappers), `powerful` (module agents under `agents/powerful/`), or **`hybrid`** (default).

---

## 8. Reports, guardrails, and consistency

- **`report/report_generator.py`** — `generate_report`, `run_final_research_governor`; strict release gate, domain patches, **task-conditioned** canonical math and PSH enforcement.
- **`research_guardrails.py`** — Immutable domain controller, symbol registry, consistency audits used in the strict refinement path.

Additional markdown docs in the repo (e.g. auto-consistency engine) may describe **older** report behavior; the **task-native / forecast-gated** behavior is implemented in code as described in [§4](#4-trust-governance-and-domain-safety).

---

## 9. Streamlit application

```bash
streamlit run app.py
```

- Form: topic, constraints, goals, strict lock, agent mode, optional domain picks.
- Calls **`run_orion_vnext`** with asyncio.
- Tabs: executive summary & mission, literature, **synthesis (proposal + dynamic + governor)**, runtime, benchmarks, explainability, agents & council, publication, constraints, recency policy.

---

## 10. Memory (Pinecone)

- **`memmory/vector_store.py`** — intentional directory name for import compatibility.
- Stores research cycles (topic, report, plan, evaluation, literature summary, gap, user id).
- Env: `PINECONE_*`, `ORION_MEMORY_SCOPE`, `ORION_USER_ID`, embedding model flags (see `.env.example` patterns in [§13](#13-environment-variables-reference)).

---

## 11. HTTP server and n8n

- **`orion_server.py`** — HTTP API (e.g. health, research trigger); n8n optional.
- **`workflows/n8n_client.py`** — webhook integration; failures are non-fatal where wired.

---

## 12. Project structure

```text
ORION/
├── app.py                      # Streamlit UI (vNext)
├── main.py                     # Interactive / LangGraph legacy entry
├── orion_vnext_system.py       # ORION vNext async system + CLI helper
├── orion_strict_mode.py        # Mission anchor + strict blocks + forecast heuristics
├── gemini_client.py
├── scientific_memory_ledger.py # Contradiction / ledger hooks
├── agents/
│   ├── coordinator_agent.py    # LangGraph pipeline
│   ├── goal_agent.py, gap_agent.py, planner_agent.py, …
│   ├── scientific_intelligence.py
│   ├── vnext_agents.py
│   ├── powerful/               # Domain specialist modules
│   └── …
├── integrations/
│   ├── literature/             # OpenAlex, S2, arXiv, orchestrator, year policy
│   └── semantic_scholar_client.py
├── report/
│   ├── report_generator.py
│   ├── dynamic_vnext_report.py
│   └── research_proposal_format.py
├── memmory/
│   └── vector_store.py
├── config/
├── workflows/
├── health_check.py, run_test.py, demo.py, validate_integration.py, …
└── README.md                   # This file
```

---

## 13. Environment variables (reference)

**Never commit real API keys.** Use a local `.env` (gitignored). Names commonly used:

| Category | Variables |
|----------|-----------|
| **Gemini** | `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS` |
| **Semantic Scholar** | `SEMANTIC_SCHOLAR_API_KEY`, `SEMANTIC_SCHOLAR_CONTACT`, `ORION_S2_*`, `ORION_LITERATURE_*` |
| **OpenAlex** | Contact / mailto related vars (see `providers_openalex.py`) |
| **Literature bundle** | `ORION_VNEXT_LITERATURE_BUNDLE_K`, `ORION_LITERATURE_MIN_RANKED`, `ORION_LITERATURE_RANK_MIN_SCORE_RELAXED` |
| **Recency** | Policy helpers in `year_policy.py` (window and min year exposed in results) |
| **Pinecone / memory** | `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `ORION_MEMORY_SCOPE`, `ORION_USER_ID`, embedding flags |
| **vNext cache** | `ORION_DISABLE_VNEXT_CACHE` |
| **Semantic alignment** | `ORION_SEMANTIC_ALIGNMENT_MIN` |
| **RL gate** | `ORION_RL_LIT_MIN_PAPERS`, `ORION_RL_LIT_MIN_PAPERS_WEAK_TOPIC`, `ORION_RL_CONFIDENCE_MIN` |
| **Execution gate** | `ORION_GATE_MIN_REFS`, `ORION_HALT_ON_GATE_FAILURE`, `ORION_GATE_MIN_HALT_REFS` |
| **Sandbox / compute** | `ORION_AGENT_MEMORY_SANDBOX`, `ORION_COMPUTE_SAVER`, `ORION_DEBATE_SKIP_ALIGNMENT` |
| **Contradictions** | `ORION_CONTRADICTION_LOG_THRESHOLD` |
| **Planner / report toggles** | `ORION_ENABLE_PLAN_REFINEMENT`, `ORION_ENABLE_REPORT_REFINEMENT`, `ORION_ENABLE_SECTION_SELF_REPAIR`, … |
| **Performance** | `ORION_MAX_CONCURRENT_AGENTS`, `ORION_CPU_WORKERS`, `ORION_USE_PROCESS_POOL`, … |
| **n8n** | `ORION_N8N_WEBHOOK_URL` |
| **Logging** | `ORION_LOG_LEVEL` |

Exact defaults and behavior are defined in the corresponding Python modules.

---

## 14. Setup and run commands

### Dependencies

```bash
pip install -r requirements.txt
```

For edge environments, pin **transformers** to a range compatible with your `sentence-transformers` install (see [Known issues](#15-known-issues-and-compatibility)). Install **`langgraph`** separately if you rely on the legacy LangGraph coordinator (`main.py` / `run_test.py`).

### Configure `.env`

Create `.env` in the project root with at least **Gemini** and, if used, **Pinecone** and **Semantic Scholar** variables. Do not commit `.env`.

### Recommended: Streamlit + vNext

```bash
streamlit run app.py
```

### vNext from CLI (if `__main__` block present)

```bash
python orion_vnext_system.py --help
```

### Legacy interactive

```bash
python main.py
python main.py --no-n8n
```

### HTTP server

```bash
python orion_server.py --host 127.0.0.1 --port 8000
```

### Health and tests

```bash
python health_check.py
python run_test.py          # LangGraph pipeline smoke
python validate_integration.py
```

---

## 15. Known issues and compatibility

- **`google-generativeai`** may emit deprecation notices; migrating to **`google.genai`** is a future cleanup.
- **Transformers** version band: avoid bleeding-edge dev releases that break `sentence-transformers` (see older README notes; pin compatible versions in production).
- **`langgraph`** is required for the **full** LangGraph coordinator; vNext path does not depend on it for the Streamlit default flow.
- **`memmory/`** directory name is **intentional** for import compatibility.
- External services (S2 rate limits, OpenAlex polite pool, Pinecone quota) affect retrieval richness; the UI surfaces warnings when literature is thin.

---

## 16. Security

- **`.env` is gitignored** — do not commit API keys, webhook secrets, or Pinecone keys.
- Rotate any key that was ever pasted into a chat log or committed by mistake.

---

## 17. License

See **`LICENSE`** in the repository root.

---

## Additional documentation

Older focused docs (if still present in the tree) may describe the **auto-consistency release gate** in detail; they complement but do not replace the **vNext + task-native** behavior documented above. When in doubt, **trust the code paths** in `orion_vnext_system.py`, `orion_strict_mode.py`, `agents/scientific_intelligence.py`, `agents/planner_agent.py`, and `report/report_generator.py`.
