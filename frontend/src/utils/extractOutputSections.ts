import type { OrionResult } from "../types/orion";
import { sanitizeResearchText } from "./sanitizeReport";

export type EnterpriseOutputSection = {
  id: string;
  title: string;
  body: string;
};

function str(v: unknown, max = 12000): string {
  if (v == null) return "";
  if (typeof v === "string") return sanitizeResearchText(v).slice(0, max);
  if (typeof v === "object") {
    try {
      return sanitizeResearchText(JSON.stringify(v, null, 2)).slice(0, max);
    } catch {
      return "";
    }
  }
  return sanitizeResearchText(String(v)).slice(0, max);
}

function evalScoresBlock(result: OrionResult): string {
  const ev = result.evaluation;
  if (!ev) return "";
  if (typeof ev === "string") return str(ev);
  const o = ev as Record<string, unknown>;
  const lines: string[] = [];
  const breakdown = o.score_breakdown || o.breakdown;
  if (breakdown && typeof breakdown === "object") {
    for (const [k, v] of Object.entries(breakdown as Record<string, unknown>)) {
      lines.push(`${k.replace(/_/g, " ")}: ${typeof v === "number" ? v.toFixed(2) : v}`);
    }
  }
  for (const key of ["overall_score", "total_score", "feasibility_score", "novelty_score", "scientific_rigor_score"]) {
    if (o[key] != null) lines.push(`${key.replace(/_/g, " ")}: ${o[key]}`);
  }
  if (!lines.length) return str(ev, 4000);
  return lines.join("\n");
}

function stressBlock(result: OrionResult): string {
  const parts: string[] = [];
  const ev = result.evaluation;
  if (ev && typeof ev === "object") {
    const o = ev as Record<string, unknown>;
    const stress = o.stress_test || o.stress_testing || o.robustness;
    if (stress) parts.push(str(stress, 3000));
  }
  const refl = str(result.reflection, 2000);
  if (refl && /stress|robust|ablation|sensitivity/i.test(refl)) parts.push(refl);
  const plan = str((result as { plan?: string }).plan, 2500);
  if (plan && /stress|robust|failure mode/i.test(plan)) parts.push(plan);
  return parts.join("\n\n");
}

function benchmarkRisks(result: OrionResult): string {
  const bench = result.benchmark_intelligence;
  if (!bench) return "";
  const lines: string[] = [];
  if (bench.mandatory_baselines?.length) {
    lines.push("Mandatory baselines:\n" + bench.mandatory_baselines.map((b) => `• ${b}`).join("\n"));
  }
  if (bench.benchmark_risks?.length) {
    lines.push("Benchmark risks:\n" + bench.benchmark_risks.map((b) => `• ${b}`).join("\n"));
  }
  const council = str(result.scientific_council, 2000);
  if (council) lines.push(council);
  return lines.join("\n\n");
}

function systemsRealism(result: OrionResult): string {
  const parts: string[] = [];
  const ug = (result.universal_governance || result.universal_core || {}) as Record<string, unknown>;
  const deploy = ug.deployment_realism as Record<string, unknown> | undefined;
  if (deploy) parts.push(str(deploy, 2000));
  const integrity = str(result.integrity_report, 2500);
  if (integrity && /deploy|latency|realism|operational/i.test(integrity)) parts.push(integrity);
  const readiness = str(result.publication_readiness, 1500);
  if (readiness) parts.push(readiness);
  return parts.join("\n\n");
}

export function buildEnterpriseOutputSections(result: OrionResult): EnterpriseOutputSection[] {
  const sections: EnterpriseOutputSection[] = [];

  const hypotheses = str(result.hypotheses, 8000);
  if (hypotheses) {
    sections.push({
      id: "hypotheses",
      title: "Research questions & hypotheses",
      body: hypotheses,
    });
  }

  const stress = stressBlock(result);
  if (stress) {
    sections.push({
      id: "stress",
      title: "Stress testing framework",
      body: stress,
    });
  }

  const bench = benchmarkRisks(result);
  if (bench) {
    sections.push({
      id: "benchmark",
      title: "Benchmark risks & scientific concerns",
      body: bench,
    });
  }

  const realism = systemsRealism(result);
  if (realism) {
    sections.push({
      id: "realism",
      title: "Systems realism requirements",
      body: realism,
    });
  }

  const scores = evalScoresBlock(result);
  if (scores) {
    sections.push({
      id: "evaluation",
      title: "Evaluation scores",
      body: scores,
    });
  }

  if (sections.length === 0) {
    const synth = str(result.structured_synthesis || result.executive_summary, 6000);
    if (synth) {
      sections.push({ id: "synthesis", title: "Research synthesis", body: synth });
    }
  }

  return sections;
}
