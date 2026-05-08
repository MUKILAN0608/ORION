from pathlib import Path
import textwrap


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "agents" / "powerful"
BASE.mkdir(parents=True, exist_ok=True)
(BASE / "__init__.py").write_text("", encoding="utf-8")

(BASE / "common.py").write_text(
    textwrap.dedent(
        """
        from __future__ import annotations

        from dataclasses import dataclass

        from gemini_client import ask_gemini


        @dataclass(frozen=True)
        class PowerfulAgent:
            agent_id: str
            name: str
            mission: str
            expertise: str

            def run(self, topic: str, context: str = "", max_output_tokens: int = 300) -> str:
                prompt = f\"\"\"
ROLE:
You are {self.name}.

MISSION:
{self.mission}

EXPERTISE:
{self.expertise}

TOPIC:
{topic}

CONTEXT:
{context}

TASK:
Provide high-signal research analysis with:
1) strongest insight
2) unresolved risk
3) recommended next experiment

Keep output evidence-oriented, concise, and publication-aware.
\"\"\"
                try:
                    return ask_gemini(
                        prompt=prompt,
                        generation_config={
                            "temperature": 0.12,
                            "top_p": 0.75,
                            "top_k": 40,
                            "max_output_tokens": max_output_tokens,
                        },
                    )
                except Exception as exc:
                    return f"{self.name} fallback: unavailable ({exc})"


        def build_powerful_agent(agent_id: str, name: str, mission: str, expertise: str) -> PowerfulAgent:
            return PowerfulAgent(agent_id=agent_id, name=name, mission=mission, expertise=expertise)
        """
    ).strip()
    + "\n",
    encoding="utf-8",
)

agents = [
    ("research_director_agent", "Research Director Agent", "Define mission and strategic research direction.", "Research program strategy and scientific portfolio steering"),
    ("coordinator_agent", "Coordinator Agent", "Orchestrate all stage transitions and execution cadence.", "Multi-agent orchestration and pipeline reliability"),
    ("domain_routing_agent", "Domain Routing Agent", "Route topic to the highest-value domain experts.", "Domain relevance matching and expert selection"),
    ("task_decomposition_agent", "Task Decomposition Agent", "Decompose complex research into executable scientific subtasks.", "Problem decomposition and dependency planning"),
    ("mcp_agent", "MCP Agent", "Manage model context protocol and memory/tool routing.", "Context governance and protocol composition"),
    ("workflow_governance_agent", "Workflow Governance Agent", "Validate workflow correctness and stage invariants.", "Process validation and governance controls"),
    ("agent_communication_agent", "Agent Communication Agent", "Standardize inter-agent communication and synthesis.", "Cross-agent signal harmonization"),
    ("goal_agent", "Goal Agent", "Extract precise objective and research constraints.", "Objective engineering and scope definition"),
    ("literature_agent", "Literature Agent", "Synthesize literature evidence grounded in sources.", "Evidence extraction and synthesis"),
    ("web_intelligence_agent", "Web Intelligence Agent", "Collect live web/scholarly intelligence signals.", "Live intelligence collection and triage"),
    ("citation_analysis_agent", "Citation Analysis Agent", "Analyze citation structures and influence dynamics.", "Citation graph interpretation"),
    ("trend_detection_agent", "Trend Detection Agent", "Detect emerging research trends and momentum.", "Trend mining and trajectory analysis"),
    ("gap_analysis_agent", "Gap Analysis Agent", "Identify unresolved technical/scientific gaps.", "Gap mining and problem framing"),
    ("novelty_detection_agent", "Novelty Detection Agent", "Assess idea uniqueness and incremental vs substantive novelty.", "Novelty calibration"),
    ("planner_agent", "Planner Agent", "Generate publication-oriented executable research plans.", "Experimental design planning"),
    ("hypothesis_generation_agent", "Hypothesis Generation Agent", "Generate testable scientific hypotheses.", "Hypothesis engineering"),
    ("research_strategy_agent", "Research Strategy Agent", "Choose research direction under uncertainty.", "Strategic scientific decision support"),
    ("evaluation_agent", "Evaluation Agent", "Evaluate plan quality and methodological rigor.", "Rubric-based research evaluation"),
    ("reflection_agent", "Reflection Agent", "Identify limitations and next-iteration improvements.", "Critical reflection and revision"),
    ("consistency_validation_agent", "Consistency Validation Agent", "Validate internal consistency across outputs.", "Consistency and coherence assurance"),
    ("quantum_nlp_agent", "Quantum NLP Agent", "Run quantum-inspired semantic reasoning.", "Quantum semantic signal extraction"),
    ("semantic_similarity_agent", "Semantic Similarity Agent", "Compute advanced semantic alignments.", "Semantic relevance estimation"),
    ("interdisciplinary_fusion_agent", "Interdisciplinary Fusion Agent", "Fuse cross-domain insights into coherent ideas.", "Interdisciplinary synthesis"),
    ("knowledge_graph_agent", "Knowledge Graph Agent", "Build research knowledge graph structures.", "Entity-relation graph construction"),
    ("graph_reasoning_agent", "Graph Reasoning Agent", "Perform graph traversal and inferential reasoning.", "Graph-based scientific inference"),
    ("concept_linking_agent", "Concept Linking Agent", "Link semantically related concepts and mechanisms.", "Conceptual linkage modeling"),
    ("semantic_compression_agent", "Semantic Compression Agent", "Compress context while preserving evidence signal.", "Loss-aware context compression"),
    ("memory_intelligence_agent", "Memory Intelligence Agent", "Prioritize memory retrieval and retention strategy.", "Memory policy intelligence"),
    ("research_integrity_agent", "Research Integrity Agent", "Enforce scientific integrity and evidence discipline.", "Integrity and validity assurance"),
    ("hallucination_prevention_agent", "Hallucination Prevention Agent", "Detect and suppress unsupported claims.", "Hallucination risk control"),
    ("vector_memory_agent", "Vector Memory Agent", "Handle vector retrieval and semantic memory operations.", "Vector search operations"),
    ("graph_memory_agent", "Graph Memory Agent", "Handle graph memory retrieval operations.", "Graph memory traversal"),
    ("cache_optimization_agent", "Cache Optimization Agent", "Optimize cache reuse and avoid recomputation.", "Inference caching strategy"),
    ("dataset_discovery_agent", "Dataset Discovery Agent", "Find candidate datasets for the research topic.", "Dataset scouting and suitability checks"),
    ("embedding_management_agent", "Embedding Management Agent", "Manage embedding generation strategy.", "Embedding policy and quality"),
    ("context_filtering_agent", "Context Filtering Agent", "Filter irrelevant context before downstream reasoning.", "Context denoising"),
    ("retrieval_ranking_agent", "Retrieval Ranking Agent", "Rank evidence snippets by relevance and reliability.", "Relevance ranking"),
    ("resource_optimization_agent", "Resource Optimization Agent", "Optimize compute and model call allocation.", "Resource allocation optimization"),
    ("artificial_intelligence_agent", "Artificial Intelligence Agent", "Provide general AI domain expertise.", "AI foundations and systems"),
    ("machine_learning_agent", "Machine Learning Agent", "Provide machine learning expertise.", "ML methods and validation"),
    ("deep_learning_agent", "Deep Learning Agent", "Provide deep learning expertise.", "Neural architectures and optimization"),
    ("reinforcement_learning_agent", "Reinforcement Learning Agent", "Provide reinforcement learning expertise.", "Sequential decision learning"),
    ("natural_language_processing_agent", "Natural Language Processing Agent", "Provide NLP expertise.", "Language modeling and text intelligence"),
    ("computer_vision_agent", "Computer Vision Agent", "Provide computer vision expertise.", "Visual representation learning"),
    ("robotics_agent", "Robotics Agent", "Provide robotics expertise.", "Robotic perception and control"),
    ("distributed_systems_agent", "Distributed Systems Agent", "Provide distributed systems expertise.", "Scalable distributed computing"),
    ("cybersecurity_agent", "Cybersecurity Agent", "Provide cybersecurity expertise.", "Security modeling and threat analysis"),
    ("data_science_agent", "Data Science Agent", "Provide data science expertise.", "Statistical analysis and data workflows"),
    ("quantum_computing_agent", "Quantum Computing Agent", "Provide quantum computing expertise.", "Quantum algorithms and information"),
    ("human_ai_interaction_agent", "Human-AI Interaction Agent", "Provide HAI expertise.", "Human-centered AI"),
    ("climate_science_agent", "Climate Science Agent", "Provide climate science expertise.", "Climate systems and forecasting"),
    ("hydrology_agent", "Hydrology Agent", "Provide hydrology expertise.", "Hydrological dynamics modeling"),
    ("flood_prediction_agent", "Flood Prediction Agent", "Provide flood prediction expertise.", "Flood risk and forecasting"),
    ("air_pollution_agent", "Air Pollution Agent", "Provide air pollution expertise.", "Atmospheric pollution modeling"),
    ("geospatial_analysis_agent", "Geospatial Analysis Agent", "Provide geospatial analysis expertise.", "Spatial analytics and GIS reasoning"),
    ("remote_sensing_agent", "Remote Sensing Agent", "Provide remote sensing expertise.", "Satellite and sensor data interpretation"),
    ("ocean_systems_agent", "Ocean Systems Agent", "Provide ocean systems expertise.", "Marine and ocean dynamics"),
    ("atmospheric_systems_agent", "Atmospheric Systems Agent", "Provide atmospheric systems expertise.", "Atmospheric process modeling"),
    ("healthcare_ai_agent", "Healthcare AI Agent", "Provide healthcare AI expertise.", "Clinical AI systems"),
    ("bioinformatics_agent", "Bioinformatics Agent", "Provide bioinformatics expertise.", "Computational biology methods"),
    ("medical_imaging_agent", "Medical Imaging Agent", "Provide medical imaging expertise.", "Diagnostic image analytics"),
    ("epidemiology_agent", "Epidemiology Agent", "Provide epidemiology expertise.", "Population health modeling"),
    ("neuroscience_agent", "Neuroscience Agent", "Provide neuroscience expertise.", "Neural and cognitive systems"),
    ("drug_discovery_agent", "Drug Discovery Agent", "Provide drug discovery expertise.", "Computational therapeutic discovery"),
    ("energy_systems_agent", "Energy Systems Agent", "Provide energy systems expertise.", "Energy optimization and modeling"),
    ("smart_grid_agent", "Smart Grid Agent", "Provide smart grid expertise.", "Grid intelligence and control"),
    ("transportation_systems_agent", "Transportation Systems Agent", "Provide transportation expertise.", "Transport system optimization"),
    ("industrial_systems_agent", "Industrial Systems Agent", "Provide industrial systems expertise.", "Industrial process intelligence"),
    ("materials_science_agent", "Materials Science Agent", "Provide materials science expertise.", "Materials discovery and characterization"),
    ("smart_cities_agent", "Smart Cities Agent", "Provide smart city expertise.", "Urban system intelligence"),
    ("iot_systems_agent", "IoT Systems Agent", "Provide IoT systems expertise.", "Sensor networks and edge intelligence"),
    ("economics_agent", "Economics Agent", "Provide economics expertise.", "Economic modeling and policy tradeoffs"),
    ("financial_systems_agent", "Financial Systems Agent", "Provide financial systems expertise.", "Financial dynamics and risk modeling"),
    ("policy_analysis_agent", "Policy Analysis Agent", "Provide policy analysis expertise.", "Policy impact reasoning"),
    ("behavioral_science_agent", "Behavioral Science Agent", "Provide behavioral science expertise.", "Behavioral modeling"),
    ("social_systems_agent", "Social Systems Agent", "Provide social systems expertise.", "Complex social dynamics"),
    ("education_technology_agent", "Education Technology Agent", "Provide EdTech expertise.", "Learning system design"),
    ("scopus_recommendation_agent", "Scopus Recommendation Agent", "Recommend Scopus-indexed publication venues.", "Venue recommendation and fit analysis"),
    ("research_impact_agent", "Research Impact Agent", "Estimate potential impact of proposed research.", "Impact pathway estimation"),
    ("publication_readiness_agent", "Publication Readiness Agent", "Assess publication readiness and quality.", "Publication quality assessment"),
]

for module_name, name, mission, expertise in agents:
    mod_text = textwrap.dedent(
        f"""
        from agents.powerful.common import build_powerful_agent


        agent = build_powerful_agent(
            agent_id="{module_name}",
            name="{name}",
            mission="{mission}",
            expertise="{expertise}",
        )


        def run(topic: str, context: str = "", max_output_tokens: int = 300) -> str:
            return agent.run(topic=topic, context=context, max_output_tokens=max_output_tokens)
        """
    ).strip() + "\n"
    (BASE / f"{module_name}.py").write_text(mod_text, encoding="utf-8")

registry_lines = ["from importlib import import_module", "", "AGENT_MODULES = ["]
registry_lines.extend([f'    "{name}",' for name, _, _, _ in agents])
registry_lines.extend(
    [
        "]",
        "",
        "def run_agent(module_name: str, topic: str, context: str = '', max_output_tokens: int = 300) -> str:",
        "    mod = import_module(f'agents.powerful.{module_name}')",
        "    return mod.run(topic=topic, context=context, max_output_tokens=max_output_tokens)",
        "",
        "def list_agents():",
        "    return list(AGENT_MODULES)",
    ]
)
(BASE / "registry.py").write_text("\n".join(registry_lines) + "\n", encoding="utf-8")

print(f"Generated {len(agents)} powerful agent modules in {BASE}")
