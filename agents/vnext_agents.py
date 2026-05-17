from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from gemini_client import ask_gemini


@dataclass(frozen=True)
class AgentSpec:
    agent_id: str
    name: str
    category: str
    mission: str


def build_agent_registry() -> Dict[str, AgentSpec]:
    specs = [
        AgentSpec("research_director", "Research Director Agent", "core_control", "Define strategic research mission and global objective framing."),
        AgentSpec("coordinator", "Coordinator Agent", "core_control", "Orchestrate pipeline execution and agent sequencing."),
        AgentSpec("domain_routing", "Domain Routing Agent", "core_control", "Route workload to relevant domain experts."),
        AgentSpec("task_decomposition", "Task Decomposition Agent", "core_control", "Decompose topic into executable research subtasks."),
        AgentSpec("mcp", "MCP Agent", "core_control", "Coordinate context and tool-routing policy."),
        AgentSpec("workflow_governance", "Workflow Governance Agent", "core_control", "Validate orchestration correctness and stage transitions."),
        AgentSpec("agent_communication", "Agent Communication Agent", "core_control", "Synthesize cross-agent messages into shared working context."),
        AgentSpec("goal", "Goal Agent", "core_reasoning", "Extract and refine research objectives."),
        AgentSpec("literature", "Literature Agent", "core_reasoning", "Retrieve and synthesize literature evidence."),
        AgentSpec("web_intelligence", "Web Intelligence Agent", "core_reasoning", "Collect live web and scholarly intelligence signals."),
        AgentSpec("citation_analysis", "Citation Analysis Agent", "core_reasoning", "Infer citation concentration and influence patterns."),
        AgentSpec("trend_detection", "Trend Detection Agent", "core_reasoning", "Identify emerging directions and momentum clusters."),
        AgentSpec("gap_analysis", "Gap Analysis Agent", "core_reasoning", "Extract unresolved scientific and methodological gaps."),
        AgentSpec("novelty_detection", "Novelty Detection Agent", "core_reasoning", "Assess originality and contribution space."),
        AgentSpec("planner", "Planner Agent", "core_reasoning", "Generate publication-oriented research plans."),
        AgentSpec("hypothesis_generation", "Hypothesis Generation Agent", "core_reasoning", "Produce testable hypotheses from evidence."),
        AgentSpec("research_strategy", "Research Strategy Agent", "core_reasoning", "Select strategy based on risk, novelty, and feasibility."),
        AgentSpec("evaluation", "Evaluation Agent", "core_reasoning", "Score plans and hypotheses."),
        AgentSpec("reflection", "Reflection Agent", "core_reasoning", "Identify limitations and future work."),
        AgentSpec("consistency_validation", "Consistency Validation Agent", "core_reasoning", "Check logical and methodological consistency."),
        AgentSpec("quantum_nlp", "Quantum NLP Agent", "advanced_semantic", "Detect hidden semantic relations with quantum-inspired reasoning."),
        AgentSpec("semantic_similarity", "Semantic Similarity Agent", "advanced_semantic", "Perform advanced semantic alignment checks."),
        AgentSpec("interdisciplinary_fusion", "Interdisciplinary Fusion Agent", "advanced_semantic", "Fuse cross-domain evidence into coherent research directions."),
        AgentSpec("knowledge_graph", "Knowledge Graph Agent", "advanced_semantic", "Build topic-specific scientific knowledge graph."),
        AgentSpec("graph_reasoning", "Graph Reasoning Agent", "advanced_semantic", "Run graph traversal and relationship reasoning."),
        AgentSpec("concept_linking", "Concept Linking Agent", "advanced_semantic", "Link semantically related concepts across evidence sources."),
        AgentSpec("semantic_compression", "Semantic Compression Agent", "advanced_semantic", "Compress context while retaining high-signal evidence."),
        AgentSpec("memory_intelligence", "Memory Intelligence Agent", "advanced_semantic", "Prioritize memory usage according to task stage."),
        AgentSpec("research_integrity", "Research Integrity Agent", "advanced_semantic", "Enforce scientific soundness and evidential discipline."),
        AgentSpec("hallucination_prevention", "Hallucination Prevention Agent", "advanced_semantic", "Filter unsupported claims from generated content."),
        AgentSpec("scientific_critic", "Scientific Critic Agent", "advanced_semantic", "Challenge assumptions, stress-test causal claims, and surface hidden tradeoffs."),
        AgentSpec("reproducibility_auditor", "Reproducibility Auditor Agent", "advanced_semantic", "Audit splits, leakage, seeds, compute budgets, and reporting completeness."),
        AgentSpec("benchmark_validator", "Benchmark Validator Agent", "advanced_semantic", "Validate benchmark choices, fairness of comparisons, and baseline adequacy."),
        AgentSpec("scientific_reviewer", "Scientific Reviewer Agent", "publication", "Act as strict peer reviewer: clarity, evidence sufficiency, and publishability risks."),
        AgentSpec("vector_memory", "Vector Memory Agent", "infra_memory", "Perform vector retrieval and memory persistence coordination."),
        AgentSpec("graph_memory", "Graph Memory Agent", "infra_memory", "Manage graph memory retrieval strategy."),
        AgentSpec("cache_optimization", "Cache Optimization Agent", "infra_memory", "Reuse cached artifacts to reduce redundant calls."),
        AgentSpec("dataset_discovery", "Dataset Discovery Agent", "infra_memory", "Identify candidate public datasets aligned to domain."),
        AgentSpec("embedding_management", "Embedding Management Agent", "infra_memory", "Coordinate embedding generation policy."),
        AgentSpec("context_filtering", "Context Filtering Agent", "infra_memory", "Filter irrelevant or noisy context."),
        AgentSpec("retrieval_ranking", "Retrieval Ranking Agent", "infra_memory", "Rank retrieved context by relevance and evidence value."),
        AgentSpec("resource_optimization", "Resource Optimization Agent", "infra_memory", "Minimize unnecessary LLM and retrieval operations."),
        AgentSpec("artificial_intelligence", "Artificial Intelligence Agent", "domain_expert", "General AI research expert."),
        AgentSpec("machine_learning", "Machine Learning Agent", "domain_expert", "ML methodology expert."),
        AgentSpec("deep_learning", "Deep Learning Agent", "domain_expert", "Deep neural architecture expert."),
        AgentSpec("reinforcement_learning", "Reinforcement Learning Agent", "domain_expert", "Policy learning and sequential decision expert."),
        AgentSpec("natural_language_processing", "Natural Language Processing Agent", "domain_expert", "NLP methods and language modeling expert."),
        AgentSpec("computer_vision", "Computer Vision Agent", "domain_expert", "Visual modeling and perception expert."),
        AgentSpec("robotics", "Robotics Agent", "domain_expert", "Embodied intelligence and control expert."),
        AgentSpec("distributed_systems", "Distributed Systems Agent", "domain_expert", "Scalable computation and systems expert."),
        AgentSpec("cybersecurity", "Cybersecurity Agent", "domain_expert", "Security modeling and adversarial risk expert."),
        AgentSpec("data_science", "Data Science Agent", "domain_expert", "Statistical modeling and data workflow expert."),
        AgentSpec("quantum_computing", "Quantum Computing Agent", "domain_expert", "Quantum information and algorithm expert."),
        AgentSpec("human_ai_interaction", "Human-AI Interaction Agent", "domain_expert", "Human-centered AI and interaction design expert."),
        AgentSpec("climate_science", "Climate Science Agent", "domain_expert", "Climate processes and modeling expert."),
        AgentSpec("hydrology", "Hydrology Agent", "domain_expert", "Hydrologic systems and forecasting expert."),
        AgentSpec("flood_prediction", "Flood Prediction Agent", "domain_expert", "Flood prediction and risk modeling expert."),
        AgentSpec("air_pollution", "Air Pollution Agent", "domain_expert", "Air quality and pollutant forecasting expert."),
        AgentSpec("geospatial_analysis", "Geospatial Analysis Agent", "domain_expert", "Spatial modeling and geospatial analytics expert."),
        AgentSpec("remote_sensing", "Remote Sensing Agent", "domain_expert", "Satellite and remote sensing data expert."),
        AgentSpec("ocean_systems", "Ocean Systems Agent", "domain_expert", "Ocean dynamics and marine systems expert."),
        AgentSpec("atmospheric_systems", "Atmospheric Systems Agent", "domain_expert", "Atmospheric process and forecasting expert."),
        AgentSpec("healthcare_ai", "Healthcare AI Agent", "domain_expert", "Clinical AI research expert."),
        AgentSpec("bioinformatics", "Bioinformatics Agent", "domain_expert", "Genomic and biological data expert."),
        AgentSpec("medical_imaging", "Medical Imaging Agent", "domain_expert", "Medical image analysis expert."),
        AgentSpec("epidemiology", "Epidemiology Agent", "domain_expert", "Population health and epidemiological modeling expert."),
        AgentSpec("neuroscience", "Neuroscience Agent", "domain_expert", "Neural systems and cognitive modeling expert."),
        AgentSpec("drug_discovery", "Drug Discovery Agent", "domain_expert", "Computational drug discovery expert."),
        AgentSpec("energy_systems", "Energy Systems Agent", "domain_expert", "Energy system modeling expert."),
        AgentSpec("smart_grid", "Smart Grid Agent", "domain_expert", "Grid optimization and reliability expert."),
        AgentSpec("transportation_systems", "Transportation Systems Agent", "domain_expert", "Transport networks and mobility systems expert."),
        AgentSpec("industrial_systems", "Industrial Systems Agent", "domain_expert", "Industrial optimization and control expert."),
        AgentSpec("materials_science", "Materials Science Agent", "domain_expert", "Materials modeling and discovery expert."),
        AgentSpec("smart_cities", "Smart Cities Agent", "domain_expert", "Urban informatics and systems integration expert."),
        AgentSpec("iot_systems", "IoT Systems Agent", "domain_expert", "IoT sensing and edge intelligence expert."),
        AgentSpec("economics", "Economics Agent", "domain_expert", "Economic modeling and policy trade-off expert."),
        AgentSpec("financial_systems", "Financial Systems Agent", "domain_expert", "Financial systems and market modeling expert."),
        AgentSpec("policy_analysis", "Policy Analysis Agent", "domain_expert", "Policy impact and governance expert."),
        AgentSpec("behavioral_science", "Behavioral Science Agent", "domain_expert", "Behavioral modeling and intervention expert."),
        AgentSpec("social_systems", "Social Systems Agent", "domain_expert", "Complex social system dynamics expert."),
        AgentSpec("education_technology", "Education Technology Agent", "domain_expert", "Learning systems and education AI expert."),
        AgentSpec("scopus_recommendation", "Scopus Recommendation Agent", "publication", "Recommend Scopus-indexed conference/journal targets."),
        AgentSpec("research_impact", "Research Impact Agent", "publication", "Estimate potential scientific and practical impact."),
        AgentSpec("publication_readiness", "Publication Readiness Agent", "publication", "Assess publication readiness and evidence sufficiency."),
        AgentSpec("perf_load_balancer", "Agent Load Balancer", "performance", "Distribute concurrent agent work, cap hot paths, and prevent orchestration bottlenecks."),
        AgentSpec("perf_health_monitor", "Agent Health Monitor", "performance", "Detect stalled or failing agents, latency spikes, and retry-worthy failure patterns."),
        AgentSpec("perf_context_priority", "Context Prioritization Agent", "performance", "Rank memory and evidence segments for injection; drop low-value context under budget."),
        AgentSpec("perf_execution_optimizer", "Execution Optimization Agent", "performance", "Reduce redundant LLM calls, fuse similar specialist queries, and streamline graph transitions."),
        AgentSpec("perf_token_efficiency", "Token Efficiency Agent", "performance", "Minimize prompt size while preserving scientific fidelity and citation anchors."),
        AgentSpec("perf_branch_pruning", "Branch Pruning Agent", "performance", "Prune weak reasoning branches; prioritize high-confidence hypotheses and plans."),
        AgentSpec("perf_benchmarking", "Agent Benchmarking Agent", "performance", "Compare specialist outputs for latency vs. signal quality; suggest orchestration tuning."),
    ]
    return {spec.agent_id: spec for spec in specs}


def route_domain_expert_agents(topic: str) -> List[str]:
    lowered = (topic or "").lower()
    selected = ["artificial_intelligence", "machine_learning", "data_science"]

    keyword_routes: List[Tuple[Tuple[str, ...], List[str]]] = [
        (("air", "pollution", "aqi", "pm2.5", "atmospheric"), ["air_pollution", "atmospheric_systems", "climate_science", "geospatial_analysis"]),
        (("flood", "hydrology", "runoff", "watershed"), ["hydrology", "flood_prediction", "geospatial_analysis", "remote_sensing"]),
        (("medical", "clinical", "biomarker", "disease", "health"), ["healthcare_ai", "bioinformatics", "medical_imaging", "epidemiology"]),
        (("language", "text", "nlp", "llm"), ["natural_language_processing", "human_ai_interaction"]),
        (("vision", "image", "video"), ["computer_vision", "remote_sensing"]),
        (("energy", "grid", "power"), ["energy_systems", "smart_grid", "industrial_systems"]),
        (("finance", "economic", "policy"), ["economics", "financial_systems", "policy_analysis"]),
        (("city", "urban", "iot", "transport"), ["smart_cities", "iot_systems", "transportation_systems"]),
    ]

    for markers, agents in keyword_routes:
        if any(marker in lowered for marker in markers):
            selected.extend(agents)

    unique_ordered: List[str] = []
    for item in selected:
        if item not in unique_ordered:
            unique_ordered.append(item)
    return unique_ordered


def decompose_research_tasks(topic: str) -> List[str]:
    return [
        f"Define mission and constraints for: {topic}",
        "Collect evidence from literature and web intelligence",
        "Analyze citation and trend dynamics",
        "Run semantic, graph, and memory reasoning",
        "Detect research gaps and novelty opportunities",
        "Generate hypotheses and strategy options",
        "Evaluate feasibility, integrity, and hallucination risk",
        "Produce publication readiness and impact guidance",
    ]


def run_specialist_brief(
    agent_name: str,
    mission: str,
    topic: str,
    context: str,
    max_tokens: int = 280,
    model_name: str = "gemini-1.5-flash",
) -> str:
    # Quantum NLP agent → full QIPSR power brief (reuses session analysis when primed)
    if "quantum" in (agent_name or "").lower() and "nlp" in (agent_name or "").lower():
        try:
            from agents.quantum_nlp_service import (
                get_session_analysis,
                run_quantum_nlp_agent,
                skip_quantum_llm_agent,
                trim_context_for_quantum,
            )

            if skip_quantum_llm_agent():
                from agents.quantum_nlp_service import build_quantum_brief

                analysis = get_session_analysis(topic, trim_context_for_quantum(context))
                return build_quantum_brief(analysis, topic).strip()
            return run_quantum_nlp_agent(topic, trim_context_for_quantum(context)).strip()
        except Exception:
            pass

    prompt = f"""
ROLE:
You are {agent_name}.

MISSION:
{mission}

TOPIC:
{topic}

CONTEXT:
{context}

TASK:
Provide one concise expert brief with:
1) key insight
2) evidence-aware risk
3) recommendation

Keep output compact and research-oriented.
"""
    config = {"temperature": 0.1, "top_p": 0.7, "max_output_tokens": max_tokens}
    try:
        return ask_gemini(prompt=prompt, generation_config=config, model_name=model_name)
    except Exception as exc:
        return f"{agent_name} fallback brief: unavailable ({exc})."
