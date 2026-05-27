import type { OrionResult } from "../types/orion";
import { refineProse } from "./refineText";
import { sanitizeResearchText } from "./sanitizeReport";

function pickString(v: unknown, max = 12000): string {
  if (typeof v !== "string" || !v.trim()) return "";
  const t = v.trim();
  return t.length > max ? `${t.slice(0, max)}…` : t;
}

const CONSTRAINT_LINE =
  /^(constraints?|domain\s*lock|research\s*constraints?|combined\s*constraints|goals?|objective)\s*:/i;
const GOVERNANCE_NOISE =
  /ORION\s*X|BINDING|MISSION\s*INTEGRITY|ontology\s*lock|validator-first|governance|FORBIDDEN/i;

export type ResearchBrief = {
  topic: string;
  problemStatement: string;
  researchGap: string;
  noveltyNote: string;
  constraints: string[];
};

/** Strip constraints, governance boilerplate, and mission headers from problem text. */
export function extractCoreProblemStatement(raw: string): string {
  if (!raw.trim()) return "";
  const lines = sanitizeResearchText(raw)
    .split(/\n+/)
    .map((l) => l.trim())
    .filter(Boolean);

  const kept: string[] = [];
  for (const line of lines) {
    if (CONSTRAINT_LINE.test(line)) continue;
    if (line.startsWith("- Constraints:") || line.startsWith("- Goals:")) continue;
    if (line.startsWith("- Selected Domains:") || line.startsWith("- Domain lock:")) continue;
    if (GOVERNANCE_NOISE.test(line) && line.length < 120) continue;
    if (/^ORION vNext Mission/i.test(line)) continue;
    kept.push(line);
  }

  let text = kept.join("\n").trim();
  text = text.replace(/\*\*Constraints?\*\*[\s\S]*?(?=\n\n|\*\*|$)/gi, "").trim();
  text = text.replace(/Research constraints:[\s\S]*?(?=\n\n|Expected outcomes|$)/gi, "").trim();
  return refineProse(text, 10000);
}

export function buildResearchBrief(
  result: OrionResult | null,
  topic: string,
  constraintLines: string[] = []
): ResearchBrief {
  const constraints = constraintLines.map((c) => c.trim()).filter(Boolean);

  if (!result) {
    return {
      topic: topic.trim(),
      problemStatement: "",
      researchGap: "",
      noveltyNote: "",
      constraints,
    };
  }

  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;
  const gapFromLit = pickString(lit.gap_summary ?? lit.research_gap ?? lit.gap_novelty_brief);
  const problemFromLit = pickString(
    lit.problem_statement ?? lit.mission_problem ?? lit.dominant_mission_reading
  );

  const gap =
    pickString(result.research_gap_contract?.summary) ||
    pickString((result as { gap_dossier?: string }).gap_dossier) ||
    gapFromLit ||
    pickString(result.graph_intelligence, 1200);

  const problemRaw =
    problemFromLit ||
    pickString(result.executive_summary, 900) ||
    pickString(result.mission);

  const novelty =
    pickString(result.novelty_validation) ||
    pickString((result as { novelty?: string }).novelty) ||
    pickString(lit.novelty_assessment);

  return {
    topic: topic.trim() || pickString(result.mission, 400) || "Research mission",
    problemStatement: extractCoreProblemStatement(problemRaw),
    researchGap: refineProse(gap, 10000),
    noveltyNote: refineProse(novelty, 8000),
    constraints,
  };
}
