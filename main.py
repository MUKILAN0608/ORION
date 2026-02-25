import asyncio
import sys
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("orion")


def run():
    """Main entry point with error handling."""
    try:
        # Delay import to avoid hanging on transformers at module load
        from agents.coordinator_agent import run_research_pipeline
        
        logger.info("=" * 70)
        logger.info("ORION RESEARCH PIPELINE")
        logger.info("=" * 70)
        
        try:
            topic = input("Enter research topic: ").strip()
        except EOFError:
            # If stdin is closed, use default
            logger.warning("No input available, using default topic")
            topic = "machine learning optimization"
        
        if not topic:
            logger.error("Error: Topic cannot be empty")
            sys.exit(1)
        
        logger.info(f"Research Topic: {topic}\n")
        logger.info("Running ORION pipeline...\n")

        try:
            final_report = asyncio.run(run_research_pipeline(topic))

            print("\n========== FINAL REPORT ==========\n")
            print(final_report)
            logger.info("✓ Pipeline completed successfully")
            return 0
        
        except KeyboardInterrupt:
            logger.warning("Pipeline interrupted by user")
            return 1
        except Exception as pipeline_error:
            logger.error(f"Pipeline execution failed: {pipeline_error}")
            import traceback
            logger.error(traceback.format_exc())
            return 1
    
    except ImportError as ie:
        logger.error(f"Failed to import required modules: {ie}")
        return 1
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return 1


if __name__ == "__main__":
    run()