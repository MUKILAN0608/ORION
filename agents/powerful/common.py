from __future__ import annotations

from dataclasses import dataclass

from gemini_client import ask_gemini


@dataclass(frozen=True)
class DomainPowerfulAgent:
    agent_id: str
    name: str
    domain: str
    detailed_prompt: str

    def run(self, topic: str, context: str = "", max_output_tokens: int = 500) -> str:
        prompt = f"""
SYSTEM ROLE:
You are {self.name}, a domain-specific research expert for {self.domain}.

DETAILED EXECUTION PROMPT:
{self.detailed_prompt}

TOPIC:
{topic}

UPSTREAM CONTEXT:
{context}

OUTPUT FORMAT:
1) Domain-grounded insight
2) Evidence-backed gap
3) Method recommendation
4) Evaluation protocol
5) Risk and mitigation

Constraints:
- Keep claims conservative and evidence-aligned.
- No fabricated facts, datasets, or benchmark results.
- Keep output publication-oriented.
"""
        try:
            return ask_gemini(
                prompt=prompt,
                generation_config={
                    "temperature": 0.1,
                    "top_p": 0.75,
                    "top_k": 40,
                    "max_output_tokens": max_output_tokens,
                },
            )
        except Exception as exc:
            return f"{self.name} fallback: {exc}"


def build_domain_powerful_agent(agent_id: str, name: str, domain: str, detailed_prompt: str) -> DomainPowerfulAgent:
    return DomainPowerfulAgent(
        agent_id=agent_id,
        name=name,
        domain=domain,
        detailed_prompt=detailed_prompt,
    )
