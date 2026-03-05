# ORION AI

ORION is an agentic AI framework for autonomous research workflows. It combines multi-agent reasoning, async orchestration, hypothesis tree search, workflow execution through n8n, and report generation in one end-to-end pipeline.

## Key Features
  
- LangGraph-based multi-agent coordinator (goal, literature, gap, planner, evaluator, reflection)
- Async orchestration with retry/self-healing wrappers for critical agent calls
- Quantum-inspired tree search to generate and score multiple hypotheses in parallel
- Optional n8n workflow execution stage with safe fallback and timeout handling
- Centralized Gemini client for consistent generation config and model fallback handling
- Pinecone-backed memory layer for research-cycle persistence and context retrieval
- **Auto-Consistency Release Gate:** built-in 10-rule validator ensures every strict-mode report passes journal-submission-ready quality checks automatically (dataset unification, symbol consistency, canonical metrics, reproducibility fields, claim calibration, domain purity, etc.)
- Structured final report generation across all pipeline stages
- Runtime hardening in `main.py` (`--no-n8n`, safer input handling, clear error traces)
- Health check, integration test, smoke checks, and demo/simulation modes

### Auto-Consistency Engine

Every strict-mode report is automatically validated and repaired through a **deterministic 10-rule release gate** before output:

1. Dataset consistency (unified resolution statements)
2. Symbol/notation unification (L_mem, tau, PSH)
3. Canonical metric definitions (PSH equation)
4. Deterministic baseline rules (E_b formulation)
5. Complete reproducibility fields (source, span, resolution, policy, split, testing)
6. Temporal logic validation (horizon/resolution alignment)
7. Claim calibration (journal-neutral tone)
8. Domain purity (no cross-domain contamination)
9. Contiguity & non-monotonicity (explicit PSH behavior statements)
10. Mathematical sanity (all symbols defined, equations closed)

**Documentation:**
- [Full Engine Documentation](AUTO_CONSISTENCY_ENGINE_DOCS.md)
- [Implementation Summary](AUTO_CONSISTENCY_ENGINE_SUMMARY.md)
- [Quick Reference](CONSISTENCY_QUICK_REFERENCE.md)

**Usage:** Enabled by default in strict mode (`strict_domain_lock=True`). Reports are automatically repaired through up to 4 cycles with deterministic fallback to guarantee compliance.

## Full Feature Availability

- **Coordinator:** LangGraph state graph with conditional n8n routing
- **Goal Agent:** strict objective extraction with low-hallucination prompt controls
- **Literature Agent:** arXiv retrieval + grounded synthesis from provided abstracts only
- **Gap Agent:** explicit research-gap extraction with evidence-focused formatting
- **Planner Agent:** professional experiment plan generation with dataset policy controls
- **Evaluation Agent:** lightweight compatibility scoring for plan selection and evaluation
- **Reflection Agent:** conservative interpretation of measured outcomes
- **Memory System:** Pinecone index creation, store, retrieve, and graceful degradation
- **Workflow Integration:** n8n webhook with timeout, HTTP error handling, and non-blocking failure behavior
- **Run Modes:** interactive, automated test, demo, no-n8n run, Pinecone roundtrip check

## Why Pinecone Is Used

Pinecone is used as the long-term vector memory backend so ORION can reuse prior research context across runs.

- Persists previous topic/plan/report/evaluation cycles for later retrieval
- Enables context carryover into new literature and planning stages
- Reduces repeated work when topics are related across sessions
- Operates as optional infrastructure: pipeline continues if Pinecone is unavailable
- Uses shared namespace by default (`ORION_MEMORY_SCOPE=shared`) for single-workspace continuity; set `user` for multi-user isolation

## Current Known Issues

- The project currently uses `google-generativeai`, which shows a deprecation warning; migration to `google.genai` is recommended.
- **Important:** Requires stable `transformers` version (4.30.0-4.56.x). Development versions (e.g., 4.57.0.dev0) cause import errors with `sentence-transformers`.
- Requires `langgraph` for full multi-agent orchestration; system falls back to linear pipeline if unavailable.
- n8n webhook endpoint may return non-2xx responses depending on external workflow configuration; pipeline fallback is active.
- Memory uses semantic embeddings when a compatible local model is available (`sentence-transformers`), with deterministic fallback for compatibility.
- `memmory/` directory name is intentionally preserved for compatibility with existing imports.
- For multi-user deployments, pass `--user-id` per request/session and set `ORION_MEMORY_SCOPE=user`.
- Auto-consistency engine requires `strict_domain_lock=True` (default) to activate the release gate; set `False` only for debugging raw LLM output.

## Pipeline Overview

1. Goal Understanding: convert user topic into structured objectives
2. Literature Analysis: summarize relevant research context
3. Gap Identification: extract actionable research gap
4. Hypothesis Tree Search: generate and score multiple plans
5. Workflow Execution: send selected plan to n8n
6. Evaluation and Reflection: assess quality and produce insights
7. Report Generation: compile final end-to-end report

## Project Structure

```text
agents/
	coordinator_agent.py
	goal_agent.py
	literature_agent.py
	gap_agent.py
	planner_agent.py
	evaluation_agent.py
	reflection_agent.py
workflows/
	n8n_client.py
report/
	report_generator.py
memmory/
	vector_store.py
main.py
gemini_client.py
health_check.py
run_test.py
demo.py
```

## Setup

### 1) Create environment and install dependencies

```bash
pip install google-generativeai python-dotenv requests feedparser pinecone sentence-transformers "transformers>=4.30.0,<4.57" langgraph
```

### Optional memory isolation settings

```env
ORION_MEMORY_SCOPE=user
ORION_USER_ID=local-user
```

When memory is retrieved, ORION now prioritizes concise historical signals from prior literature summaries and gap dossiers rather than re-injecting full past report content.

### 2) Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=orion-research-memory
```

### 3) Configure n8n webhook (optional/custom)

Set `ORION_N8N_WEBHOOK_URL` in `.env` for your n8n endpoint.

Default configured endpoint:

```env
ORION_N8N_WEBHOOK_URL=http://localhost:5678/webhook-test/research-trigger
```

## Run Modes

- Interactive mode:

```bash
python main.py
```

- Interactive mode without n8n stage:

```bash
python main.py --no-n8n
```

- Dedicated no-n8n runner:

```bash
python run_without_n8n.py --topic "your topic"
```

- HTTP server mode:

```bash
python orion_server.py --host 127.0.0.1 --port 8000
```

By default, server mode runs with n8n disabled. To allow n8n calls, start with:

```bash
python orion_server.py --allow-n8n
```

- Server health check:

```bash
curl http://127.0.0.1:8000/health
```

- Server research endpoint:

```bash
curl -X POST http://127.0.0.1:8000/run-research -H "Content-Type: application/json" -d '{"topic":"AI-based urban flood forecasting with meteorological data","strict_domain_lock":true,"use_n8n":false}'
```

- Public URL example (ngrok):

```bash
curl -X POST https://cc96-2409-40f4-a9-4d9-9570-5813-a254-bc7f.ngrok-free.app/run-research -H "Content-Type: application/json" -d '{"topic":"AI-based urban flood forecasting with meteorological data","strict_domain_lock":true,"use_n8n":false}'
```

- Pinecone roundtrip smoke check:

```bash
python run_with_pinecone_check.py
```

- Automated test mode:

```bash
python run_test.py
```

- Health check mode:

```bash
python health_check.py
```

- Demo/simulation mode:

```bash
python demo.py
```

## Issues Addressed

This repository now addresses the major integration and runtime issues:

- Fixed broken module wiring between entrypoint, coordinator, and agent functions
- Fixed import path mismatch for memory package (`memmory` usage)
- Replaced missing/undefined function flows with compatible wrappers
- Implemented missing report generator so pipeline can finish successfully
- Added robust n8n error handling (timeouts, connection errors, safe fallback)
- Centralized Gemini calling behavior to avoid key/config mismatch across agents
- Added safer runtime handling in `main.py` for input and execution errors
- Added optional memory fallback so pipeline continues even if memory deps are unavailable

## Reliability Notes

- n8n failures do not crash the pipeline; they are logged and execution continues
- Retry wrappers are used for critical agent stages
- Health checks validate environment, imports, and webhook reachability

## Security Note

- `.env` is ignored via `.gitignore`
- Do not commit API keys or secrets to source control

## Recommended First Run

```bash
python health_check.py
python main.py
```

## License

See `LICENSE`.
