import type { OrionResult } from "../types/orion";

/** True when the pipeline produced usable output (even in degraded / halted mode). */
export function hasUsableOrionResult(result: OrionResult | null | undefined): boolean {
  if (!result) return false;
  const report = String(
    result.final_report ||
      result.research_proposal_markdown ||
      result.formatted_report ||
      result.structured_synthesis ||
      ""
  ).trim();
  if (report.length > 400) return true;
  const gap = String(
    (result.research_gap_contract as { summary?: string } | undefined)?.summary ||
      (result as { gap_dossier?: string }).gap_dossier ||
      ""
  ).trim();
  return gap.length > 80;
}
