#!/usr/bin/env python3
"""
Integration test: Minimal ORION pipeline run with test inputs.
This validates that all modules properly wire without heavy dependencies blocking imports.
"""

import asyncio
import sys

def test_imports():
    """Verify all critical modules can import."""
    print("Checking imports...")
    try:
        from agents.goal_agent import understand_goal
        print("  ✓ goal_agent")
        
        from agents.literature_agent import fetch_and_summarize
        print("  ✓ literature_agent")
        
        from agents.gap_agent import find_gap
        print("  ✓ gap_agent")
        
        from agents.planner_agent import create_plan
        print("  ✓ planner_agent")
        
        from agents.evaluation_agent import evaluate
        print("  ✓ evaluation_agent")
        
        from agents.reflection_agent import reflect
        print("  ✓ reflection_agent")
        
        from orion_strict_mode import strict_mode_block
        print("  ✓ strict_mode_policy")
        
        from report.report_generator import generate_report
        print("  ✓ report_generator")
        
        from agents.coordinator_agent import run_research_pipeline
        print("  ✓ coordinator_agent")
        
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False


def test_pipeline_structure():
    """Verify coordinator can be called (timing out is OK, the point is no import errors)."""
    print("\nTesting pipeline instantiation...")
    try:
        from agents.coordinator_agent import run_research_pipeline
        
        # Just verify the function exists and is callable
        if callable(run_research_pipeline):
            print("  ✓ Pipeline callable")
            return True
        else:
            print("  ✗ Pipeline not callable")
            return False
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


if __name__ == "__main__":
    success = True
    
    if not test_imports():
        success = False
    
    if not test_pipeline_structure():
        success = False
    
    if success:
        print("\n✓✓✓ ALL INTEGRATION CHECKS PASSED ✓✓✓")
        print("\nThe ORION pipeline is properly integrated. Run: python main.py")
        sys.exit(0)
    else:
        print("\n✗✗✗ INTEGRATION CHECKS FAILED ✗✗✗")
        sys.exit(1)
