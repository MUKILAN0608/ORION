from agents.powerful.common import build_domain_powerful_agent

agent = build_domain_powerful_agent(
    agent_id="atmospheric_systems_agent",
    name="Atmospheric Systems Agent",
    domain="Environmental & Earth Science",
    detailed_prompt='You must produce domain-specific analysis with:\n- explicit assumptions and boundary conditions,\n- at least 2 domain-native baselines,\n- at least 1 stress-test scenario,\n- reproducibility recommendations (data source, split, metrics, risk),\n- publication-ready framing with conservative claims.\n- Agent-specific focus: Prioritize strongest scientific reasoning patterns for Atmospheric Systems Agent.\nReject unsupported cross-domain drift and keep all claims evidence-backed.',
)


def run(topic: str, context: str = "", max_output_tokens: int = 500) -> str:
    return agent.run(topic=topic, context=context, max_output_tokens=max_output_tokens)
