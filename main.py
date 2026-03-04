import asyncio
import sys
import logging
import argparse
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("orion")


def build_domain_consistency_directive(topic: str) -> str:
    normalized_topic = (topic or "").strip()
    return (
        "You are acting as the final compiler and sanitization engine.\n"
        "Enforce strict consistency with the research domain defined by the topic.\n"
        f"Topic Domain Anchor: {normalized_topic}\n"
        "Hard constraints:\n"
        "- Never override, replace, or migrate the research field away from the topic domain.\n"
        "- Remove cross-domain contamination only; keep in-domain concepts and datasets.\n"
        "- Remove duplicates, template artifacts, and fragmented addenda.\n"
        "- Keep one canonical definition each for PSH, E_b(h), alpha = 0.05, and L_mem when present.\n"
        "- Keep reinforcement learning formalization explicit (state, action, reward, transition, observation if POMDP, optimization).\n"
        "- Apply Diebold-Mariano testing in post-hoc validation only, with consistent wording.\n"
        "- Use conservative, evidence-aligned tone.\n"
        "- Ensure reproducibility block is explicit (dataset source, time span, temporal resolution, missing-data policy, split strategy, seed control, environment, version tracking).\n"
        "- Use plain-text math notation only; no LaTeX syntax."
    )


def is_medical_topic(topic: str) -> bool:
    lowered = (topic or "").lower()
    markers = [
        "neurodegenerative",
        "neurology",
        "clinical",
        "cohort",
        "biomarker",
        "disease progression",
        "longitudinal",
        "survival analysis",
        "adni",
        "ppmi",
    ]
    return any(marker in lowered for marker in markers)


def build_combined_topic(topic: str, objective: str = "", constraints: str = "", brief: str = "") -> str:
    normalized_topic = (topic or "").strip()
    normalized_objective = (objective or "").strip()
    normalized_constraints = (constraints or "").strip()
    normalized_brief = (brief or "").strip()
    include_full_directive = os.getenv("ORION_INCLUDE_FULL_DIRECTIVE", "false").strip().lower() in {"1", "true", "yes", "on"}

    parts = [f"Topic: {normalized_topic}"]
    if normalized_brief:
        parts.append(f"Objective + Constraints: {normalized_brief}")
    else:
        merged = " | ".join(
            segment for segment in [normalized_objective, normalized_constraints] if segment
        ).strip()
        if merged:
            parts.append(f"Objective + Constraints: {merged}")
    if include_full_directive:
        parts.append("Mandatory Reviewer Directive:")
        parts.append(build_domain_consistency_directive(normalized_topic))
    return "\n".join(parts)


def run():
    """Main entry point with error handling."""
    try:
        parser = argparse.ArgumentParser(description="Run ORION research pipeline")
        parser.add_argument("--topic", type=str, default="", help="Research topic")
        parser.add_argument("--objective", type=str, default="", help="Research objective (legacy; prefer --brief)")
        parser.add_argument("--constraints", type=str, default="", help="Research constraints (legacy; prefer --brief)")
        parser.add_argument(
            "--brief",
            type=str,
            default="",
            help="Combined research brief that includes objective + constraints",
        )
        parser.add_argument(
            "--relaxed-domain-lock",
            action="store_true",
            help="Allow broader cross-domain exploration (default is strict domain lock).",
        )
        parser.add_argument(
            "--user-id",
            type=str,
            default="",
            help="User identifier for isolated memory namespace (recommended for multi-user deployments).",
        )
        args = parser.parse_args()

        # Delay import to avoid hanging on transformers at module load
        from agents.coordinator_agent import run_research_pipeline
        
        logger.info("=" * 70)
        logger.info("ORION RESEARCH PIPELINE")
        logger.info("=" * 70)
        
        topic = (args.topic or "").strip()
        objective = (args.objective or "").strip()
        constraints = (args.constraints or "").strip()
        brief = (args.brief or "").strip()
        if not topic:
            try:
                topic = input("Enter research topic: ").strip()
                brief = input("Enter objective + constraints (single input, optional): ").strip()
            except EOFError:
                logger.warning("No input available, using default topic")
                topic = "machine learning optimization"
            except KeyboardInterrupt:
                logger.warning("Input interrupted by user")
                return 1
        
        if not topic:
            logger.error("Error: Topic cannot be empty")
            sys.exit(1)

        if not brief:
            merged_brief = " | ".join(segment for segment in [objective, constraints] if segment).strip()
            if merged_brief:
                brief = merged_brief

        combined_topic = build_combined_topic(
            topic=topic,
            objective=objective,
            constraints=constraints,
            brief=brief,
        )
        
        logger.info("Research Input Prepared")
        logger.info("- Topic included")
        if brief:
            logger.info("- Objective + constraints included (single input)")
        else:
            logger.info("- Objective + constraints not provided")
        if os.getenv("ORION_INCLUDE_FULL_DIRECTIVE", "false").strip().lower() in {"1", "true", "yes", "on"}:
            logger.info("- Domain-consistency compiler directive included")
        else:
            logger.info("- Compact prompt mode enabled (faster)")
        logger.info("")
        logger.info("Running ORION pipeline...\n")
        logger.info("Step-wise update:")
        logger.info("1) Goal understanding")
        logger.info("2) Memory retrieval")
        logger.info("3) Literature synthesis")
        logger.info("4) Gap identification")
        logger.info("5) Research tree search + plan selection")
        logger.info("6) Evaluation + reflection")
        logger.info("7) Final report generation")
        logger.info("")

        try:
            final_report = asyncio.run(
                run_research_pipeline(
                    combined_topic,
                    user_id=(args.user_id or "").strip(),
                    strict_domain_lock=not args.relaxed_domain_lock,
                )
            )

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