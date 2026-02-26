# ORION AI

ORION is an agentic AI framework for autonomous research workflows. It combines multi-agent reasoning, async orchestration, hypothesis tree search, workflow execution through n8n, and report generation in one end-to-end pipeline.

## Key Features

- LangGraph-based multi-agent coordinator (goal, literature, gap, planner, evaluator, reflection)
- Async orchestration with retry/self-healing wrappers for critical agent calls
- Quantum-inspired tree search to generate and score multiple hypotheses in parallel
- Optional n8n workflow execution stage with safe fallback and timeout handling
- Centralized Gemini client for consistent generation config and model fallback handling
- Pinecone-backed memory layer for research-cycle persistence and context retrieval
- Structured final report generation across all pipeline stages
- Runtime hardening in `main.py` (`--no-n8n`, safer input handling, clear error traces)
- Health check, integration test, smoke checks, and demo/simulation modes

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

## Current Known Issues

- The project currently uses `google-generativeai`, which shows a deprecation warning; migration to `google.genai` is recommended.
- If the active shell interpreter is not the project `.venv`, some packages (for example `langgraph`) may appear missing.
- n8n webhook endpoint may return non-2xx responses depending on external workflow configuration; pipeline fallback is active.
- Memory quality currently relies on a lightweight deterministic embedding method, not a semantic embedding model.
- `memmory/` directory name is intentionally preserved for compatibility with existing imports.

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
pip install google-generativeai python-dotenv requests feedparser pinecone
```

### 2) Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=orion-research-memory
```

### 3) Configure n8n webhook (optional/custom)

Update `WEBHOOK_URL` in `workflows/n8n_client.py` if you want to use your own n8n endpoint.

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
