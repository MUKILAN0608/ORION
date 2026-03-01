#!/usr/bin/env python3
"""
ORION Startup & Health Check Script
Verifies all dependencies and strict-mode pipeline readiness before running ORION
"""

import sys
import json
import logging
import os
import importlib
from importlib import metadata
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("orion-health")


def check_env_file():
    """Verify .env file exists and has required keys."""
    logger.info("\n1. Checking Configuration (.env)")
    logger.info("-" * 70)
    
    env_file = Path(".env")
    if not env_file.exists():
        logger.error("✗ .env file not found")
        return False
    
    logger.info("✓ .env file found")
    
    # Check if GEMINI_API_KEY is set
    with open(env_file, "r") as f:
        env_content = f.read()
        if "GEMINI_API_KEY" not in env_content:
            logger.error("✗ GEMINI_API_KEY not found in .env")
            return False
        if "AIza" not in env_content:
            logger.warning("⚠ GEMINI_API_KEY appears to be placeholder")
            return True
    
    logger.info("✓ GEMINI_API_KEY is configured")
    return True


def check_imports():
    """Verify critical modules can be imported."""
    logger.info("\n2. Checking Python Modules")
    logger.info("-" * 70)
    
    required_modules = [
        ("agents.coordinator_agent", "Coordinator"),
        ("agents.goal_agent", "Goal Agent"),
        ("agents.literature_agent", "Literature Agent"),
        ("agents.gap_agent", "Gap Agent"),
        ("agents.planner_agent", "Planner Agent"),
        ("agents.evaluation_agent", "Evaluation Agent"),
        ("agents.reflection_agent", "Reflection Agent"),
        ("orion_strict_mode", "Strict Mode Policy"),
        ("report.report_generator", "Report Generator"),
        ("gemini_client", "Gemini Client"),
    ]
    
    all_ok = True
    for module_name, display_name in required_modules:
        try:
            __import__(module_name)
            logger.info(f"✓ {display_name}")
        except Exception as e:
            logger.error(f"✗ {display_name}: {e}")
            all_ok = False
    
    return all_ok


def check_pinecone_memory():
    """Check optional Pinecone memory configuration."""
    logger.info("\n4. Checking Pinecone Memory (Optional)")
    logger.info("-" * 70)

    try:
        importlib.import_module("pinecone")
        logger.info("✓ pinecone package is installed")
    except Exception:
        logger.warning("⚠ pinecone package not installed (memory fallback will be used)")
        return True

    pinecone_key = os.getenv("PINECONE_API_KEY", "").strip()
    if not pinecone_key:
        logger.warning("⚠ PINECONE_API_KEY not set (memory fallback will be used)")
        return True

    logger.info("✓ PINECONE_API_KEY detected")
    return True


def check_runtime_dependency_compatibility():
    """Validate optional runtime stacks used by ORION fallback-sensitive features."""
    logger.info("\n5. Checking Runtime Dependency Compatibility")
    logger.info("-" * 70)

    ok = True

    try:
        importlib.import_module("langgraph.graph")
        logger.info("✓ LangGraph import OK")
    except Exception as e:
        logger.warning("⚠ LangGraph unavailable (%s). Pipeline will use linear fallback.", e)

    st_ver = None
    tf_ver = None
    try:
        st_ver = metadata.version("sentence-transformers")
        tf_ver = metadata.version("transformers")
        logger.info("✓ sentence-transformers=%s | transformers=%s", st_ver, tf_ver)
    except Exception:
        logger.warning("⚠ sentence-transformers/transformers not fully installed; semantic embedding may fallback.")
        return True

    try:
        sentence_transformers = importlib.import_module("sentence_transformers")
        SentenceTransformer = getattr(sentence_transformers, "SentenceTransformer", None)
        if SentenceTransformer is None:
            logger.warning("⚠ SentenceTransformer class missing; semantic embedding may fallback.")
            return True
        _ = SentenceTransformer("all-MiniLM-L6-v2")
        logger.info("✓ Semantic embedding model load OK (all-MiniLM-L6-v2)")
    except Exception as e:
        ok = False
        logger.error("✗ Semantic embedding stack failed: %s", e)
        logger.error("  Fix: pip install -r requirements.txt")

    return ok


def check_python_version():
    """Verify Python version."""
    logger.info("\n3. Checking Python Version")
    logger.info("-" * 70)
    
    version = sys.version_info
    logger.info(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("✗ Python 3.8+ required")
        return False
    
    logger.info("✓ Python version OK")
    return True


def main():
    """Run all health checks."""
    logger.info("=" * 70)
    logger.info("ORION PIPELINE - HEALTH CHECK & STARTUP")
    logger.info("=" * 70)
    
    checks = [
        ("Python Version", check_python_version),
        ("Environment Config", check_env_file),
        ("Python Modules", check_imports),
        ("Pinecone Memory", check_pinecone_memory),
        ("Dependency Compatibility", check_runtime_dependency_compatibility),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"Error in {name}: {e}")
            results.append((name, False))
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("HEALTH CHECK SUMMARY")
    logger.info("=" * 70)
    
    all_critical_ok = True
    for name, result in results:
        status = "✓" if result else "✗"
        logger.info(f"{status} {name}")
        if name in ["Python Version", "Environment Config", "Python Modules", "Dependency Compatibility"] and not result:
            all_critical_ok = False
    
    logger.info("=" * 70)
    
    if all_critical_ok:
        logger.info("\n✓ All critical checks passed!")
        logger.info("\nYou can now run the pipeline:")
        logger.info("  python main.py     (interactive mode)")
        logger.info("  python run_test.py (automated test)")
        logger.info("  python demo.py     (simulation mode)")
        return 0
    else:
        logger.error("\n✗ Some critical checks failed!")
        logger.error("Please fix the issues above before running the pipeline.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
