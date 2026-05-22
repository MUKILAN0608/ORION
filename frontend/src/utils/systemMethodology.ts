import type { OrionResult } from "../types/orion";
import { sanitizeResearchText } from "./sanitizeReport";

function str(v: unknown, max = 8000): string {
  if (v == null) return "";
  if (typeof v === "string") return sanitizeResearchText(v).slice(0, max);
  return "";
}

/** Whole-system methodology: pipeline stages, plan, and QIPSR bundle — not literature-only. */
export function buildSystemMethodologyMarkdown(result: OrionResult | null): string {
  if (!result) return "";

  const lines: string[] = [];
  const stages = result.profiling?.stage_seconds;
  if (stages && Object.keys(stages).length > 0) {
    lines.push("## Pipeline execution stages");
    lines.push("");
    const ordered = Object.entries(stages).sort((a, b) => b[1] - a[1]);
    for (const [name, sec] of ordered) {
      lines.push(`- **${name.replace(/_/g, " ")}** — ${Number(sec).toFixed(1)}s`);
    }
    lines.push("");
  }

  const bundle = result.methodology_bundle as Record<string, unknown> | undefined;
  if (bundle && typeof bundle === "object") {
    const steps = bundle.methodology_steps ?? bundle.steps ?? bundle.pipeline_steps;
    if (Array.isArray(steps) && steps.length) {
      lines.push("## Methodology steps (QIPSR / evidence engine)");
      lines.push("");
      steps.slice(0, 24).forEach((s, i) => {
        lines.push(typeof s === "string" ? `${i + 1}. ${s}` : `${i + 1}. ${JSON.stringify(s)}`);
      });
      lines.push("");
    }
    const brief = str(bundle.gap_novelty_brief ?? bundle.methodology_summary, 4000);
    if (brief) {
      lines.push("## Methodology intelligence brief");
      lines.push("");
      lines.push(brief);
      lines.push("");
    }
  }

  const plan = str(result.plan, 6000);
  if (plan) {
    lines.push("## Technical methodology & experimental design");
    lines.push("");
    lines.push(plan);
    lines.push("");
  }

  const hyp = str(result.hypotheses, 3000);
  if (hyp) {
    lines.push("## Hypotheses & validation protocol");
    lines.push("");
    lines.push(hyp);
    lines.push("");
  }

  const proposal = str(result.research_proposal_markdown, 5000);
  if (proposal && !plan) {
    lines.push("## Research proposal methodology");
    lines.push("");
    lines.push(proposal);
  }

  return lines.join("\n").trim();
}
