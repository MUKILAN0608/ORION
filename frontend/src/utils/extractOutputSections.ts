import type { OrionResult } from "../types/orion";
import { extractCoreProblemStatement } from "./researchBrief";
import { sanitizeResearchText } from "./sanitizeReport";

export type EnterpriseOutputSection = {
  id: string;
  title: string;
  body: string;
};

const OUTPUTS_ANALYTICS_IDS = new Set([
  "stress",
  "deployment",
  "risk",
  "repro",
  "verdict",
]);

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

function missionIdentity(result: OrionResult, topic: string): string {
  const lines: string[] = [];
  const title = topic.trim() || str(result.mission, 400) || "Research mission";
  lines.push(`**Title:** ${title}`);
  const collapse = result.semantic_collapse as Record<string, unknown> | undefined;
  if (collapse?.collapsed_ontology) {
    lines.push(`**Mission ontology:** ${String(collapse.collapsed_ontology)}`);
  }
  const reg = collapse?.registry_key ?? (result.ontology_lock as Record<string, unknown> | undefined)?.registry_key;
  if (reg) lines.push(`**Registry:** ${String(reg)}`);
  const goals = str((result as { goals?: string }).goals, 800);
  if (goals && !/constraint/i.test(goals)) lines.push(`**Stated goals:** ${goals}`);
  return lines.join("\n\n");
}

function problemDefinition(result: OrionResult): string {
  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;
  const fromLit = str(lit.problem_statement ?? lit.mission_problem ?? lit.dominant_mission_reading);
  const raw =
    fromLit ||
    str(result.executive_summary, 2000) ||
    str(result.mission);
  return extractCoreProblemStatement(raw);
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
  for (const key of [
    "overall_score",
    "total_score",
    "feasibility_score",
    "novelty_score",
    "scientific_rigor_score",
    "publication_readiness",
  ]) {
    if (o[key] != null) lines.push(`${key.replace(/_/g, " ")}: ${o[key]}`);
  }
  const nov = str(result.novelty_validation, 2000);
  if (nov) lines.push(nov);
  const ready = str(result.publication_readiness, 1500);
  if (ready) lines.push(ready);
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
  if (refl && /stress|robust|ablation|sensitivity|ood/i.test(refl)) parts.push(refl);
  const fail = str(result.failure_diagnostics, 2500);
  if (fail) parts.push(fail);
  return parts.join("\n\n");
}

function benchmarkGovernance(result: OrionResult): string {
  const bench = result.benchmark_intelligence;
  const lines: string[] = [];
  if (bench?.mandatory_baselines?.length) {
    lines.push("Mandatory baselines:\n" + bench.mandatory_baselines.map((b) => `• ${b}`).join("\n"));
  }
  if (bench?.benchmark_risks?.length) {
    lines.push("Benchmark risks:\n" + bench.benchmark_risks.map((b) => `• ${b}`).join("\n"));
  }
  const council = str(result.scientific_council, 2000);
  if (council) lines.push(council);
  return lines.join("\n\n");
}

function deploymentRealism(result: OrionResult): string {
  const parts: string[] = [];
  const ug = (result.universal_governance || result.universal_core || {}) as Record<string, unknown>;
  const deploy = ug.deployment_realism as Record<string, unknown> | undefined;
  if (deploy) parts.push(str(deploy, 2000));
  const plan = str((result as { plan?: string }).plan, 4000);
  if (plan && /latency|jetson|edge|fps|compute|throughput|deploy|quantiz/i.test(plan)) {
    parts.push(plan);
  }
  const integrity = str(result.integrity_report, 2000);
  if (integrity && /deploy|latency|operational/i.test(integrity)) parts.push(integrity);
  return parts.join("\n\n");
}

function riskGovernance(result: OrionResult): string {
  const parts: string[] = [];
  const fail = str(result.failure_diagnostics, 3000);
  if (fail) parts.push(fail);
  const hall = str(result.hallucination_report, 2000);
  if (hall) parts.push(hall);
  const integrity = str(result.integrity_report, 2000);
  if (integrity) parts.push(integrity);
  const warnings = result.research_pipeline_warnings;
  if (warnings?.length) {
    parts.push(
      "Pipeline governance warnings:\n" +
        warnings
          .filter((w) => !/constraint|gemini_preflight|combined_constraints/i.test(w))
          .slice(0, 12)
          .map((w) => `• ${w}`)
          .join("\n")
    );
  }
  return parts.join("\n\n");
}

function reproducibility(result: OrionResult): string {
  const plan = str((result as { plan?: string }).plan, 4000);
  const refl = str(result.reflection, 2000);
  const parts: string[] = [];
  if (plan && /reproduc|seed|artifact|version|dataset/i.test(plan)) parts.push(plan);
  if (refl && /reproduc|seed|artifact/i.test(refl)) parts.push(refl);
  if (!parts.length && plan) {
    const slice = plan.split(/\n/).filter((l) => /reproduc|seed|artifact|version/i.test(l));
    if (slice.length) parts.push(slice.join("\n"));
    else parts.push(plan.slice(0, 2500));
  }
  return parts.join("\n\n");
}

function governanceSectionDefs(result: OrionResult): EnterpriseOutputSection[] {
  return [
    { id: "stress", title: "7. Stress Testing", body: stressBlock(result) },
    { id: "deployment", title: "8. Deployment Realism", body: deploymentRealism(result) },
    { id: "risk", title: "9. Risk Governance", body: riskGovernance(result) },
    { id: "repro", title: "10. Reproducibility", body: reproducibility(result) },
    {
      id: "verdict",
      title: "11. Scientific Verdict",
      body: [
        evalScoresBlock(result),
        str(result.publication_readiness, 1500),
        str(result.executive_summary, 4000),
        str(result.final_report, 6000),
      ]
        .filter(Boolean)
        .join("\n\n"),
    },
  ];
}

/** Full 11-section report for PDF (sections 1–11, no constraints). */
export function buildFullReportOutputSections(
  result: OrionResult,
  topic: string
): EnterpriseOutputSection[] {
  const defs: EnterpriseOutputSection[] = [
    { id: "identity", title: "1. Research Identity", body: missionIdentity(result, topic) },
    { id: "problem", title: "2. Problem Definition", body: problemDefinition(result) },
    { id: "gap", title: "3. Research Gap", body: str(result.gap_dossier || result.gap, 10000) },
    {
      id: "contribution",
      title: "4. Scientific Contribution",
      body: [str(result.novelty, 8000), str(result.novelty_validation, 4000)].filter(Boolean).join("\n\n"),
    },
    {
      id: "architecture",
      title: "5. Technical Architecture",
      body: [str(result.plan, 8000), str(result.hypotheses, 5000)].filter(Boolean).join("\n\n"),
    },
    { id: "benchmark", title: "6. Benchmark Governance", body: benchmarkGovernance(result) },
    ...governanceSectionDefs(result),
  ];

  return defs.filter((s) => s.body.trim().length > 0);
}

/** Outputs tab: sections 7–11 only. */
export function buildEnterpriseOutputSections(result: OrionResult): EnterpriseOutputSection[] {
  const sections = governanceSectionDefs(result).filter((s) => s.body.trim().length > 0);
  if (sections.length > 0) return sections;

  const synth = str(result.structured_synthesis || result.executive_summary, 4000);
  if (synth) return [{ id: "verdict", title: "11. Scientific Verdict", body: synth }];
  return [];
}

/** Analytics tab: sections 7–11. */
export function buildAnalyticsOutputSections(result: OrionResult): EnterpriseOutputSection[] {
  return buildEnterpriseOutputSections(result).filter((s) => OUTPUTS_ANALYTICS_IDS.has(s.id));
}
