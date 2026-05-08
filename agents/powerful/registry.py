from importlib import import_module

DOMAIN_AGENT_MODULES = [
    "artificial_intelligence_agent",
    "machine_learning_agent",
    "deep_learning_agent",
    "reinforcement_learning_agent",
    "natural_language_processing_agent",
    "computer_vision_agent",
    "robotics_agent",
    "distributed_systems_agent",
    "cybersecurity_agent",
    "data_science_agent",
    "quantum_computing_agent",
    "human_ai_interaction_agent",
    "climate_science_agent",
    "hydrology_agent",
    "flood_prediction_agent",
    "air_pollution_agent",
    "geospatial_analysis_agent",
    "remote_sensing_agent",
    "ocean_systems_agent",
    "atmospheric_systems_agent",
    "healthcare_ai_agent",
    "bioinformatics_agent",
    "medical_imaging_agent",
    "epidemiology_agent",
    "neuroscience_agent",
    "drug_discovery_agent",
    "energy_systems_agent",
    "smart_grid_agent",
    "transportation_systems_agent",
    "industrial_systems_agent",
    "materials_science_agent",
    "smart_cities_agent",
    "iot_systems_agent",
    "economics_agent",
    "financial_systems_agent",
    "policy_analysis_agent",
    "behavioral_science_agent",
    "social_systems_agent",
    "education_technology_agent",
]

def run_agent(module_name: str, topic: str, context: str = '', max_output_tokens: int = 500) -> str:
    mod = import_module(f'agents.powerful.{module_name}')
    return mod.run(topic=topic, context=context, max_output_tokens=max_output_tokens)

def list_agents():
    return list(DOMAIN_AGENT_MODULES)
