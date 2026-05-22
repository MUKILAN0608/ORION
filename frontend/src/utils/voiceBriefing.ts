import type { LiteratureRef, OrionResult } from "../types/orion";
import { buildResearchBrief } from "./researchBrief";
import { sanitizeResearchText } from "./sanitizeReport";

export function buildVoiceBriefingScript(
  result: OrionResult,
  topic: string,
  refCount: number
): string {
  const brief = buildResearchBrief(result, topic);
  const method = sanitizeResearchText(result.research_proposal_markdown || "").slice(0, 1200);
  const synthesis = sanitizeResearchText(
    result.executive_summary || result.structured_synthesis || ""
  ).slice(0, 900);

  const parts = [
    `Research briefing for ${brief.topic}.`,
    brief.problemStatement
      ? `The core problem is: ${brief.problemStatement.slice(0, 500)}`
      : "",
    brief.researchGap
      ? `The literature reveals this gap: ${brief.researchGap.slice(0, 600)}`
      : "Prior work leaves measurable gaps that this mission targets.",
    method
      ? `The proposed methodology emphasizes: ${method.slice(0, 400)}`
      : "",
    synthesis ? `Key findings include: ${synthesis.slice(0, 400)}` : "",
    `This synthesis draws on ${refCount} indexed sources.`,
    brief.noveltyNote ? `Novelty assessment: ${brief.noveltyNote.slice(0, 300)}` : "",
    "Open the Briefing panel to ask follow-up questions about limitations in prior literature.",
  ];
  return parts.filter(Boolean).join("\n\n");
}

export function briefingAgentReply(
  userMessage: string,
  result: OrionResult | null,
  topic: string,
  refCount: number
): string {
  const q = userMessage.toLowerCase().trim();
  const brief = buildResearchBrief(result, topic);

  if (!result) {
    return "Complete a research run first. I can then explain gaps, methodology, and what prior literature lacks.";
  }
  if (/gap|lack|missing|limitation/.test(q)) {
    return (
      brief.researchGap ||
      "The indexed literature shows under-explored areas relative to your mission—see the Research gap card and Literature map for cluster-level gaps."
    );
  }
  if (/method|approach|protocol|how/.test(q)) {
    const m = sanitizeResearchText(result.research_proposal_markdown || "");
    return m.slice(0, 800) || "See the Methodology section for the full proposed protocol.";
  }
  if (/literature|paper|source|prior|past/.test(q)) {
    return `This run indexed ${refCount} sources. Prior work often lacks integrated benchmarks, cross-domain validation, and deployment realism—your gap dossier highlights where the field stops short.`;
  }
  if (/novel|new|original/.test(q)) {
    return brief.noveltyNote || "Novelty validation is in your run outputs; ask specifically about a sub-topic for a sharper answer.";
  }
  if (/problem|mission|topic/.test(q)) {
    return brief.problemStatement || brief.topic;
  }
  return `Regarding "${userMessage.slice(0, 80)}": ${sanitizeResearchText(result.executive_summary || "").slice(0, 500) || "Explore Literature and Methodology sections, or ask about gaps, methodology, or prior literature limitations."}`;
}
