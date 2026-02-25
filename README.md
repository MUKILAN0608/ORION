# ORION AI

ORION is an agentic AI framework for autonomous research workflows. It combines multi-agent reasoning, async orchestration, hypothesis tree search, workflow execution through n8n, and report generation in one end-to-end pipeline.

## Key Features

- Multi-agent pipeline for goal understanding, literature analysis, gap detection, planning, evaluation, and reflection
- Async coordinator with parallel execution and retry/self-healing wrappers
- Quantum-inspired tree search to generate multiple hypothesis plans and select the best one
- n8n webhook integration for external workflow execution
- Centralized Gemini client usage across agents
- Consolidated research report generation
- Optional memory integration with graceful fallback behavior
- Health check, automated test, and demo modes for faster verification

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
pip install google-generativeai python-dotenv requests feedparser faiss-cpu sentence-transformers
```

### 2) Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

### 3) Configure n8n webhook (optional/custom)

Update `WEBHOOK_URL` in `workflows/n8n_client.py` if you want to use your own n8n endpoint.

## Run Modes

- Interactive mode:

```bash
python main.py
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
