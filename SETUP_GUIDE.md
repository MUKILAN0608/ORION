# ORION AI - Complete Setup & Execution Guide

## ✓ System Status: READY TO RUN

All critical checks have passed:
- ✓ Python 3.11.8 (Python 3.8+ required)
- ✓ .env configuration with GEMINI_API_KEY
- ✓ All 10 Python modules properly integrated
- ✓ N8N webhook accessible and reachable

## Environment Setup (Recommended)

Use the project virtual environment and install pinned dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

This avoids common runtime warnings such as:
- `LangGraph unavailable; using linear fallback pipeline`
- `Semantic embedding unavailable ... PreTrainedModel`

---

## How to Run the Pipeline

### Option 1: Interactive Mode (Recommended)
```bash
python main.py
```
You'll be prompted to enter a research topic, then the pipeline will run and display the final report.

**Example:**
```
Enter research topic: quantum computing error correction
```

### Option 2: Automated Test Mode
```bash
python run_test.py
```
Runs the complete pipeline automatically with a predefined test topic. Ideal for validating integration.

### Option 3: Demo/Simulation Mode
```bash
python demo.py
```
Shows the complete pipeline flow with simulated outputs. No external API calls. Good for understanding the workflow.

### Option 4: Health Check
```bash
python health_check.py
```
Verifies all system components are ready before running the pipeline.

---

## N8N Webhook Configuration

The pipeline automatically sends research plans to the N8N webhook:

**Webhook URL (current ngrok deployment):** `https://0a75-2409-40f4-a9-4d9-9570-5813-a254-bc7f.ngrok-free.app/webhook-test/research-trigger`

You can override this per environment using:

```bash
ORION_N8N_WEBHOOK_URL=https://<your-ngrok-or-n8n-url>/webhook-test/research-trigger
```

### To Use Your Own N8N Instance:

1. Edit [workflows/n8n_client.py](workflows/n8n_client.py)
2. Set env var `ORION_N8N_WEBHOOK_URL` to your n8n webhook endpoint.

### N8N Webhook Features:
- Automatically called when research plans are generated
- Receives JSON payload with research plan
- Returns response that's logged in the pipeline
- Graceful fallback if webhook is unreachable
- 30-second timeout to prevent blocking

---

## Pipeline Architecture

```
┌─ User Input (Research Topic)
│
├─→ STAGE 1: Goal Understanding
│   └─ understand_goal() → Structured research objectives
│
├─→ STAGE 2: Literature Analysis
│   └─ fetch_and_summarize() → arXiv paper summary
│
├─→ STAGE 3: Gap Identification
│   └─ find_gap() → Identified research gap
│
├─→ STAGE 4: Quantum Tree Search (Parallel)
│   ├─ create_plan(hyp_1) → evaluate() → score
│   ├─ create_plan(hyp_2) → evaluate() → score
│   └─ create_plan(hyp_3) → evaluate() → score
│   └─ Select best plan
│
├─→ STAGE 5: Workflow Execution
│   └─ send_to_n8n(plan) → N8N webhook
│
├─→ STAGE 6: Evaluation
│   └─ evaluate(plan) → Quality metrics
│
├─→ STAGE 7: Reflection
│   └─ reflect(evaluation) → Analysis & insights
│
├─→ STAGE 8: Report Generation
│   └─ generate_report() → Consolidated output
│
└─→ Final Report
```

---

## Error Handling & Recovery

The pipeline includes automatic error handling:

| Component | Issue | Fallback |
|-----------|-------|----------|
| N8N Webhook | Unreachable | Pipeline continues, logs warning |
| Memory System | Failed to load | No-op function, context is empty |
| Gemini API | Rate limited | Retry decorator (3 attempts) |
| Any Agent | Timeout | Retry with exponential backoff |

All errors are logged but don't stop the pipeline execution.

---

## Configuration

### Environment Variables (.env)
```
GEMINI_API_KEY=YOUR_API_KEY_HERE
```

### To Set Your Gemini API Key:

1. Get a key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create/update `.env` file in the project root
3. Add: `GEMINI_API_KEY=your_key_here`

---

## Troubleshooting

### Issue: "GEMINI_API_KEY not found"
**Solution:** Create `.env` file with your API key
```bash
echo "GEMINI_API_KEY=your_key_here" > .env
```

### Issue: "Pipeline hangs on input"
**Solution:** Use automated mode
```bash
python run_test.py   # Automated
python demo.py       # Simulation
```

### Issue: "N8N webhook connection refused"
**Solution:** 
- Check N8N is running (if using local instance)
- Update webhook URL in `workflows/n8n_client.py`
- The pipeline will continue without n8n execution

### Issue: "Module import failed"
**Solution:** Run health check to identify the issue
```bash
python health_check.py
```

### Issue: "LangGraph unavailable; using linear fallback pipeline"
**Solution:** Install pinned dependencies and verify import health
```bash
python -m pip install -r requirements.txt
python health_check.py
```

### Issue: "Semantic embedding unavailable ... PreTrainedModel"
**Solution:** Reinstall compatible embedding stack
```bash
python -m pip install -r requirements.txt
python health_check.py
```

### Issue: "Timeout in tree search"
**Solution:** This is normal if Gemini API is slow. The retry decorator will handle it.

---

## Testing Validation

### Run All Tests:
```bash
python test_integration.py      # Quick import test
python validate_integration.py  # Detailed validation
python health_check.py          # System readiness
python demo.py                  # Workflow simulation
```

### All Validation Points:
- ✓ Syntax validation (all files compile)
- ✓ Import chain validation (all modules load)
- ✓ Function signature validation (all parameters match)
- ✓ N8N connectivity (webhook responds)
- ✓ Environment configuration (.env check)

---

## Performance Notes

- First run takes ~5-10 seconds to load modules
- Gemini API calls take 2-5 seconds each
- Tree search (~3 parallel plans) takes 10-15 seconds
- Total pipeline runtime: 30-60 seconds (depends on API latency)

---

## Key Files

| File | Purpose |
|------|---------|
| `main.py` | Main entry point |
| `run_test.py` | Automated test runner |
| `demo.py` | Simulation/demo mode |
| `health_check.py` | System validation |
| `agents/coordinator_agent.py` | Pipeline orchestrator |
| `agents/*.py` | Individual agent implementations |
| `workflows/n8n_client.py` | N8N webhook integration |
| `report/report_generator.py` | Final report assembly |
| `.env` | Configuration (API keys) |

---

## Example Execution

```bash
$ python main.py
============= ORION RESEARCH PIPELINE ==============

Enter research topic: reinforcement learning for robotics

Running ORION pipeline...

[After 30-60 seconds]

============= FINAL REPORT =============

Research Goal: Explore RL applications in robotics control

Literature Analysis:
- 5 papers analyzed from arXiv
- Key themes: sim-to-real transfer, learning efficiency
- Gap: Lack of efficient learning in constrained environments

Proposed Experimental Plan:
1. Dataset: Robotic simulation benchmarks (MuJoCo)
2. Baselines: PPO, SAC, DDPG
3. Method: Constraint-aware RL with auxiliary losses
4. Evaluation: Sample efficiency, convergence speed
5. Ablation: Study constraint influence

Results Summary:
- Novel: High (0.87 confidence)
- Feasibility: Medium (0.79)
- Impact: High (0.82)
- Publishability: Top-tier conference

Next Steps:
1. Implement baseline models
2. Run comparative experiments
3. Analyze constraint effects
4. Prepare for peer review
```

---

## Support

If you encounter any issues:

1. Run health check: `python health_check.py`
2. Check logs in terminal output
3. Try demo mode: `python demo.py`
4. Review `.env` configuration
5. Verify N8N webhook URL

---

**Status:** ✓ Ready for Production Use
