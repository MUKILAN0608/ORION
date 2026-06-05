#!/usr/bin/env python3
"""
ORION Test Runner - Automated execution with full error handling
Runs the complete pipeline without requiring interactive input
"""

import asyncio
import sys
import logging
from io import StringIO

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("orion")


async def run_orion_test():
    """Run the full ORION pipeline with error handling."""
    
    try:
        logger.info("=" * 70)
        logger.info("ORION RESEARCH PIPELINE - TEST EXECUTION")
        logger.info("=" * 70)
        
        # Import pipeline only after startup to allow graceful fallbacks
        logger.info("Loading pipeline modules...")
        try:
            from agents.coordinator_agent import run_research_pipeline
            logger.info("✓ Pipeline coordinator loaded")
        except Exception as e:
            logger.error(f"✗ Failed to load pipeline: {e}")
            return False
        
        # Test topic
        topic = "machine learning optimization techniques"
        logger.info(f"\n🔬 Research Topic: {topic}")
        
        logger.info("\n" + "=" * 70)
        logger.info("STARTING RESEARCH PIPELINE")
        logger.info("=" * 70 + "\n")
        
        # Run pipeline
        try:
            final_report = await run_research_pipeline(topic)
            
            logger.info("\n" + "=" * 70)
            logger.info("PIPELINE EXECUTION COMPLETED")
            logger.info("=" * 70 + "\n")
            
            logger.info("FINAL REPORT:")
            logger.info(final_report)
            
            return True
            
        except KeyError as e:
            logger.error(f"✗ Configuration Error (missing env var): {e}")
            logger.error("Make sure .env file has GEMINI_API_KEY set")
            return False
        
        except asyncio.TimeoutError:
            logger.error("✗ Pipeline execution timed out")
            return False
        
        except Exception as e:
            logger.error(f"✗ Pipeline execution failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
            
    except Exception as e:
        logger.error(f"✗ Unexpected error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def main():
    """Entry point."""
    try:
        success = asyncio.run(run_orion_test())
        
        if success:
            logger.info("\n✓✓✓ ORION TEST PASSED ✓✓✓")
            sys.exit(0)
        else:
            logger.info("\n✗✗✗ ORION TEST FAILED ✗✗✗")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("\n⚠ Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
