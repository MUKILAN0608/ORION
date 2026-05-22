import type { OrionResult } from "../types/orion";
import { refineProse } from "./refineText";

function pickString(v: unknown, max = 2400): string {
  if (typeof v !== "string" || !v.trim()) return "";
  const t = v.trim();
  return t.length > max ? `${t.slice(0, max)}…` : t;
}

export type ResearchBrief = {
  topic: string;
  problemStatement: string;
  researchGap: string;
  noveltyNote: string;
};

export function buildResearchBrief(result: OrionResult | null, topic: string): ResearchBrief {
  if (!result) {
    return {
      topic: topic.trim(),
      problemStatement: "",
      researchGap: "",
      noveltyNote: "",
    };
  }

  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;
  const gapFromLit = pickString(lit.gap_summary ?? lit.research_gap ?? lit.gap_novelty_brief);
  const problemFromLit = pickString(
    lit.problem_statement ?? lit.mission_problem ?? lit.dominant_mission_reading
  );

  const gap =
    pickString((result as { gap_dossier?: string }).gap_dossier) ||
    gapFromLit ||
    pickString(result.graph_intelligence, 1200);

  const problem =
    problemFromLit ||
    pickString(result.mission) ||
    pickString(result.executive_summary, 900);

  const novelty =
    pickString(result.novelty_validation) ||
    pickString((result as { novelty?: string }).novelty) ||
    pickString(lit.novelty_assessment);

  return {
    topic: topic.trim() || pickString(result.mission, 400) || "Research mission",
    problemStatement: refineProse(problem, 900),
    researchGap: refineProse(gap, 900),
    noveltyNote: refineProse(novelty, 900),
  };
}
