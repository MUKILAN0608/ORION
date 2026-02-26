#!/usr/bin/env python3
"""
ORION Startup & Health Check Script
Verifies all dependencies and n8n connectivity before running the pipeline
"""

import sys
import json
import logging
import os
import importlib
from pathlib import Path

try:
    requests = importlib.import_module("requests")
except Exception:
    requests = None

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
        ("workflows.n8n_client", "N8N Client"),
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


def check_n8n_webhook():
    """Check if n8n webhook is accessible."""
    logger.info("\n3. Checking N8N Webhook Connectivity")
    logger.info("-" * 70)
    
    webhook_url = "https://mukilz.app.n8n.cloud/webhook-test/research-trigger"
    logger.info(f"Webhook URL: {webhook_url}")

    if requests is None:
        logger.warning("⚠ requests package not installed; skipping webhook connectivity check")
        return True
    
    try:
        # Send a test request with timeout
        response = requests.post(
            webhook_url,
            json={"test": "connectivity_check"},
            timeout=5
        )
        logger.info(f"✓ Webhook is accessible (HTTP {response.status_code})")
        return True
    
    except requests.exceptions.Timeout:
        logger.warning("⚠ Webhook is slow to respond (timeout)")
        logger.warning("  The pipeline will still work but execution may be delayed")
        return True  # Not critical

    except requests.exceptions.ConnectionError:
        logger.warning("⚠ Cannot connect to N8N webhook")
        logger.warning("  Make sure N8N instance is running at the configured URL")
        logger.warning("  The pipeline can continue without webhook execution")
        return True  # Not critical

    except Exception as e:
        logger.warning(f"⚠ Webhook check failed: {e}")
        return True  # Not critical


def check_pinecone_memory():
    """Check optional Pinecone memory configuration."""
    logger.info("\n5. Checking Pinecone Memory (Optional)")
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


def check_python_version():
    """Verify Python version."""
    logger.info("\n4. Checking Python Version")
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
        ("N8N Webhook", check_n8n_webhook),
        ("Pinecone Memory", check_pinecone_memory),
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
        if name in ["Python Version", "Environment Config", "Python Modules"] and not result:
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
