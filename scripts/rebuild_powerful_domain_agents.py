from pathlib import Path
import textwrap


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "agents" / "powerful"
BASE.mkdir(parents=True, exist_ok=True)

for file_path in BASE.glob("*.py"):
    if file_path.name == "__init__.py":
        continue
    file_path.unlink(missing_ok=True)

(BASE / "__init__.py").write_text("", encoding="utf-8")

(BASE / "common.py").write_text(
    (
        "from __future__ import annotations\n\n"
        "from dataclasses import dataclass\n\n"
        "from gemini_client import ask_gemini\n\n\n"
        "@dataclass(frozen=True)\n"
        "class DomainPowerfulAgent:\n"
        "    agent_id: str\n"
        "    name: str\n"
        "    domain: str\n"
        "    detailed_prompt: str\n\n"
        "    def run(self, topic: str, context: str = \"\", max_output_tokens: int = 500) -> str:\n"
        "        prompt = f\"\"\"\n"
        "SYSTEM ROLE:\n"
        "You are {self.name}, a domain-specific research expert for {self.domain}.\n\n"
        "DETAILED EXECUTION PROMPT:\n"
        "{self.detailed_prompt}\n\n"
        "TOPIC:\n"
        "{topic}\n\n"
        "UPSTREAM CONTEXT:\n"
        "{context}\n\n"
        "OUTPUT FORMAT:\n"
        "1) Domain-grounded insight\n"
        "2) Evidence-backed gap\n"
        "3) Method recommendation\n"
        "4) Evaluation protocol\n"
        "5) Risk and mitigation\n\n"
        "Constraints:\n"
        "- Keep claims conservative and evidence-aligned.\n"
        "- No fabricated facts, datasets, or benchmark results.\n"
        "- Keep output publication-oriented.\n"
        "\"\"\"\n"
        "        try:\n"
        "            return ask_gemini(\n"
        "                prompt=prompt,\n"
        "                generation_config={\n"
        "                    \"temperature\": 0.1,\n"
        "                    \"top_p\": 0.75,\n"
        "                    \"top_k\": 40,\n"
        "                    \"max_output_tokens\": max_output_tokens,\n"
        "                },\n"
        "            )\n"
        "        except Exception as exc:\n"
        "            return f\"{self.name} fallback: {exc}\"\n\n\n"
        "def build_domain_powerful_agent(agent_id: str, name: str, domain: str, detailed_prompt: str) -> DomainPowerfulAgent:\n"
        "    return DomainPowerfulAgent(\n"
        "        agent_id=agent_id,\n"
        "        name=name,\n"
        "        domain=domain,\n"
        "        detailed_prompt=detailed_prompt,\n"
        "    )\n"
    ),
    encoding="utf-8",
)

domain_agents = [
    ("artificial_intelligence_agent", "Artificial Intelligence Agent", "AI & Computing"),
    ("machine_learning_agent", "Machine Learning Agent", "AI & Computing"),
    ("deep_learning_agent", "Deep Learning Agent", "AI & Computing"),
    ("reinforcement_learning_agent", "Reinforcement Learning Agent", "AI & Computing"),
    ("natural_language_processing_agent", "Natural Language Processing Agent", "AI & Computing"),
    ("computer_vision_agent", "Computer Vision Agent", "AI & Computing"),
    ("robotics_agent", "Robotics Agent", "AI & Computing"),
    ("distributed_systems_agent", "Distributed Systems Agent", "AI & Computing"),
    ("cybersecurity_agent", "Cybersecurity Agent", "AI & Computing"),
    ("data_science_agent", "Data Science Agent", "AI & Computing"),
    ("quantum_computing_agent", "Quantum Computing Agent", "AI & Computing"),
    ("human_ai_interaction_agent", "Human-AI Interaction Agent", "AI & Computing"),
    ("climate_science_agent", "Climate Science Agent", "Environmental & Earth Science"),
    ("hydrology_agent", "Hydrology Agent", "Environmental & Earth Science"),
    ("flood_prediction_agent", "Flood Prediction Agent", "Environmental & Earth Science"),
    ("air_pollution_agent", "Air Pollution Agent", "Environmental & Earth Science"),
    ("geospatial_analysis_agent", "Geospatial Analysis Agent", "Environmental & Earth Science"),
    ("remote_sensing_agent", "Remote Sensing Agent", "Environmental & Earth Science"),
    ("ocean_systems_agent", "Ocean Systems Agent", "Environmental & Earth Science"),
    ("atmospheric_systems_agent", "Atmospheric Systems Agent", "Environmental & Earth Science"),
    ("healthcare_ai_agent", "Healthcare AI Agent", "Health & Life Science"),
    ("bioinformatics_agent", "Bioinformatics Agent", "Health & Life Science"),
    ("medical_imaging_agent", "Medical Imaging Agent", "Health & Life Science"),
    ("epidemiology_agent", "Epidemiology Agent", "Health & Life Science"),
    ("neuroscience_agent", "Neuroscience Agent", "Health & Life Science"),
    ("drug_discovery_agent", "Drug Discovery Agent", "Health & Life Science"),
    ("energy_systems_agent", "Energy Systems Agent", "Engineering & Applied Science"),
    ("smart_grid_agent", "Smart Grid Agent", "Engineering & Applied Science"),
    ("transportation_systems_agent", "Transportation Systems Agent", "Engineering & Applied Science"),
    ("industrial_systems_agent", "Industrial Systems Agent", "Engineering & Applied Science"),
    ("materials_science_agent", "Materials Science Agent", "Engineering & Applied Science"),
    ("smart_cities_agent", "Smart Cities Agent", "Engineering & Applied Science"),
    ("iot_systems_agent", "IoT Systems Agent", "Engineering & Applied Science"),
    ("economics_agent", "Economics Agent", "Economic & Social Systems"),
    ("financial_systems_agent", "Financial Systems Agent", "Economic & Social Systems"),
    ("policy_analysis_agent", "Policy Analysis Agent", "Economic & Social Systems"),
    ("behavioral_science_agent", "Behavioral Science Agent", "Economic & Social Systems"),
    ("social_systems_agent", "Social Systems Agent", "Economic & Social Systems"),
    ("education_technology_agent", "Education Technology Agent", "Economic & Social Systems"),
]

focus_by_agent = {
    "air_pollution_agent": "Focus on pollutant forecasting with meteorological coupling and horizon-wise evaluation.",
    "flood_prediction_agent": "Focus on rainfall-runoff lag structure, peak-event behavior, and uncertainty bands.",
    "bioinformatics_agent": "Focus on biological signal quality, feature validity, and reproducible computational pipelines.",
    "medical_imaging_agent": "Focus on imaging modality bias, segmentation/classification rigor, and calibration.",
    "economics_agent": "Focus on causal assumptions, policy sensitivity, and macro-micro consistency.",
    "financial_systems_agent": "Focus on regime shifts, risk tail behavior, and stress testing under volatility.",
    "machine_learning_agent": "Focus on baseline competitiveness, ablation design, and generalization robustness.",
    "deep_learning_agent": "Focus on architecture choice, optimization stability, and overfitting controls.",
    "reinforcement_learning_agent": "Focus on state-action-reward design, off-policy risk, and deployment safety.",
    "natural_language_processing_agent": "Focus on dataset quality, linguistic coverage, and hallucination safeguards.",
}

for module_name, display_name, domain in domain_agents:
    detailed_prompt = (
        "You must produce domain-specific analysis with:\n"
        "- explicit assumptions and boundary conditions,\n"
        "- at least 2 domain-native baselines,\n"
        "- at least 1 stress-test scenario,\n"
        "- reproducibility recommendations (data source, split, metrics, risk),\n"
        "- publication-ready framing with conservative claims.\n"
        f"- Agent-specific focus: {focus_by_agent.get(module_name, f'Prioritize strongest scientific reasoning patterns for {display_name}.')}\n"
        "Reject unsupported cross-domain drift and keep all claims evidence-backed."
    )
    content = textwrap.dedent(
        f"""
        from agents.powerful.common import build_domain_powerful_agent

        agent = build_domain_powerful_agent(
            agent_id="{module_name}",
            name="{display_name}",
            domain="{domain}",
            detailed_prompt={detailed_prompt!r},
        )


        def run(topic: str, context: str = "", max_output_tokens: int = 500) -> str:
            return agent.run(topic=topic, context=context, max_output_tokens=max_output_tokens)
        """
    ).strip() + "\n"
    (BASE / f"{module_name}.py").write_text(content, encoding="utf-8")

registry = ["from importlib import import_module", "", "DOMAIN_AGENT_MODULES = ["]
registry.extend([f'    "{item[0]}",' for item in domain_agents])
registry.extend(
    [
        "]",
        "",
        "def run_agent(module_name: str, topic: str, context: str = '', max_output_tokens: int = 500) -> str:",
        "    mod = import_module(f'agents.powerful.{module_name}')",
        "    return mod.run(topic=topic, context=context, max_output_tokens=max_output_tokens)",
        "",
        "def list_agents():",
        "    return list(DOMAIN_AGENT_MODULES)",
    ]
)
(BASE / "registry.py").write_text("\n".join(registry) + "\n", encoding="utf-8")

print(f"Rebuilt agents/powerful with {len(domain_agents)} domain-specific agents only.")
