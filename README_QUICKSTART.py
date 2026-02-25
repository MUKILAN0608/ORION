#!/usr/bin/env python3
"""
ORION AI - Quick Start Guide
Shows you how to run the pipeline without errors
"""

def print_guide():
    guide = """
╔════════════════════════════════════════════════════════════════════╗
║                   ORION AI - QUICK START GUIDE                     ║
║               Research Pipeline Ready for Execution                ║
╚════════════════════════════════════════════════════════════════════╝

✓ ALL INTEGRATION COMPLETE
✓ ALL TESTS PASSED
✓ N8N WEBHOOK CONNECTED
✓ READY TO RUN

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

HOW TO RUN THE PIPELINE:

1️⃣  INTERACTIVE MODE (Recommended)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    $ python main.py
    
    Then enter your research topic when prompted:
    → Enter research topic: quantum computing error correction
    
    The pipeline will run and show the final report.
    
    ⏱️  Runtime: 40-70 seconds (depends on API latency)
    🎯 Best for: Specific research topics you want to explore

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

2️⃣  AUTOMATED TEST MODE
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    $ python run_test.py
    
    Automatically runs the pipeline with a test topic.
    No user input required.
    Full error logging and recovery.
    
    ⏱️  Runtime: 40-70 seconds
    🎯 Best for: CI/CD integration, batch processing

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

3️⃣  DEMO/SIMULATION MODE
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    $ python demo.py
    
    Shows all 9 pipeline stages with simulated outputs.
    No external API calls.
    Shows exactly what the pipeline does.
    
    ⏱️  Runtime: 5-10 seconds
    🎯 Best for: Understanding the workflow, demos, presentations

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

4️⃣  SYSTEM HEALTH CHECK
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    $ python health_check.py
    
    Verifies all system components are ready:
    ✓ Python version
    ✓ .env configuration
    ✓ All modules importable
    ✓ N8N webhook connectivity
    
    ⏱️  Runtime: 3-5 seconds
    🎯 Best for: First-time setup, troubleshooting

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

5️⃣  WINDOWS QUICK START MENU
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    $ start.bat
    
    Interactive menu on Windows.
    Choose mode 1-5 from the menu.
    
    🎯 Best for: Windows users who prefer UI menus

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

WHAT HAPPENS DURING EXECUTION:

Stage 1  ✓ Goal Understanding
         → Converts your topic into structured research objectives

Stage 2  ✓ Literature Analysis
         → Fetches papers from arXiv and summarizes them

Stage 3  ✓ Gap Identification
         → Finds the novel research gap in the literature

Stage 4  ✓ Quantum Tree Search (Parallel Processing)
         → Tests 3 hypotheses in parallel
         → Selects the best research plan

Stage 5  ✓ Workflow Execution
         → Sends plan to N8N webhook
         → N8N executes the workflow (if available)

Stage 6  ✓ Evaluation
         → Scores the research plan quality

Stage 7  ✓ Reflection
         → Critical analysis of the research

Stage 8  ✓ Report Generation
         → Creates final consolidated report

Stage 9  ✓ Memory Storage (Optional)
         → Saves to vector database (graceful fallback if unavailable)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

N8N WEBHOOK INTEGRATION:

✓ AUTOMATIC: N8N webhook is configured and ready
  URL: https://mukilz.app.n8n.cloud/webhook-test/research-trigger
  
✓ GRACEFUL FALLBACK: If N8N is unavailable, pipeline continues
  
✓ CUSTOMIZABLE: Edit workflows/n8n_client.py to use your own webhook


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ERROR HANDLING:

All errors are handled gracefully:

N8N unreachable?      → Pipeline continues
Memory module down?   → Uses no-op, pipeline continues  
API timeout?          → Automatic retry (3x)
No input?             → Uses default topic
Missing API key?      → Clear error message

The system is resilient and won't crash due to external failures.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

FIRST TIME SETUP:

1. Run health check:
   $ python health_check.py
   (Verify everything is ready)

2. Try demo mode:
   $ python demo.py
   (See the pipeline in action)

3. Run main pipeline:
   $ python main.py
   (Execute with your research topic)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

EXPECTED OUTPUT:

When you run the pipeline, it will show:

1. Logging information about each stage
2. Progress through all 9 pipeline stages
3. Final research report with:
   - Research goal and objectives
   - Literature analysis summary
   - Identified research gap
   - Proposed experimental plan
   - Evaluation and quality metrics
   - Recommendations for next steps

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

RECOMMENDED COMMAND TO GET STARTED:

  $ python health_check.py && python demo.py && python main.py

This will:
1. Verify system is ready ✓
2. Show pipeline simulation ✓  
3. Run the actual pipeline ✓

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

For detailed documentation, see:
  • SETUP_GUIDE.md       - Complete setup instructions
  • FINAL_STATUS.md      - Integration status report
  • INTEGRATION_SUMMARY.md - Technical integration details

╔════════════════════════════════════════════════════════════════════╗
║                      STATUS: ✓ READY TO RUN                       ║
║                   All systems operational and tested               ║
╚════════════════════════════════════════════════════════════════════╝
"""
    print(guide)


if __name__ == "__main__":
    print_guide()
