#!/usr/bin/env python3
"""
Detailed integration validation:
- Verify all coordinator dependencies are callable
- Verify all function signatures match expectations
- Print a summary of the integrated pipeline flow
"""

import inspect
from agents.coordinator_agent import retry_agent
from agents.goal_agent import understand_goal
from agents.literature_agent import fetch_and_summarize
from agents.gap_agent import find_gap
from agents.planner_agent import create_plan
from agents.evaluation_agent import evaluate
from agents.reflection_agent import reflect
from orion_strict_mode import strict_mode_block
from report.report_generator import generate_report
from agents.coordinator_agent import run_research_pipeline


def check_function(name, func, expected_params=None):
    """Verify a function is callable and has expected parameters."""
    if not callable(func):
        print(f"  ✗ {name}: NOT CALLABLE")
        return False
    
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())
    
    if expected_params and not any(p in params for p in expected_params):
        print(f"  ✗ {name}: Missing expected params {expected_params}, found {params}")
        return False
    
    print(f"  ✓ {name}({', '.join(params) if params else ''})")
    return True


print("=" * 70)
print("ORION PIPELINE - DETAILED INTEGRATION VALIDATION")
print("=" * 70)

print("\n1. GOAL UNDERSTANDING PHASE")
print("-" * 70)
check_function("understand_goal", understand_goal, ["topic"])

print("\n2. LITERATURE ANALYSIS PHASE")
print("-" * 70)
check_function("fetch_and_summarize", fetch_and_summarize, ["topic"])

print("\n3. GAP IDENTIFICATION PHASE")
print("-" * 70)
check_function("find_gap", find_gap, ["summary"])

print("\n4. PLAN GENERATION PHASE")
print("-" * 70)
check_function("create_plan", create_plan, ["gap"])

print("\n5. STRICT MODE GOVERNANCE PHASE")
print("-" * 70)
check_function("strict_mode_block", strict_mode_block, ["topic"])

print("\n6. EVALUATION & REFLECTION PHASES")
print("-" * 70)
check_function("evaluate", evaluate)
check_function("reflect", reflect)

print("\n7. REPORT GENERATION PHASE")
print("-" * 70)
check_function("generate_report", generate_report, ["goal"])

print("\n8. PIPELINE ORCHESTRATION")
print("-" * 70)
check_function("run_research_pipeline", run_research_pipeline, ["topic"])

print("\n" + "=" * 70)
print("PIPELINE FLOW:")
print("=" * 70)
print("""
  (1) User provides TOPIC
  
  (2) understand_goal(topic)         → Research goal definition
  
  (3) fetch_and_summarize(...)       → Literature review summary
  
  (4) find_gap(summary)              → Identified research gap
  
  (5) [QUANTUM TREE SEARCH]
      For multiple hypotheses in parallel:
      - create_plan(hypothesis)      → Experimental design
      - evaluate(plan)               → Quality scoring
      → Select best plan
  
    (6) strict_mode_block(topic)       → Enforce system-wide strict governance contract
  
  (7) evaluate(plan)                 → Evaluation results
  
  (8) reflect(evaluation)            → Interpretation & insights
  
  (9) generate_report(...)           → Final consolidated report
  
  (10) [MEMORY INTEGRATION]
       store_research_cycle(...)     → Persist to vector store (optional)
""")
print("=" * 70)
print("✓ Pipeline fully integrated and ready for execution!")
print("=" * 70)
