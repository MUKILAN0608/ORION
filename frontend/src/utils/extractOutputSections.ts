import type { OrionResult } from "../types/orion";
import { extractCoreProblemStatement } from "./researchBrief";
import { buildLiteratureFindingsBlock, buildNoveltyBlock, buildReferencesBlock } from "./literatureReport";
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
  const domain = result.domain_intelligence;
  if (domain?.primary_domain) {
    lines.push(`**Primary domain:** ${domain.primary_domain}`);
    if (domain.secondary_domain) lines.push(`**Secondary domain:** ${domain.secondary_domain}`);
    if (domain.subdomain) lines.push(`**Subdomain:** ${domain.subdomain}`);
    if (domain.application_domain) lines.push(`**Application domain:** ${domain.application_domain}`);
  }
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
  const locked = str(
    (result.problem_statement_lock as { statement?: string } | undefined)?.statement,
    2500
  );
  if (locked) return locked;
  const overview = (result.overview_contract || {}) as Record<string, unknown>;
  const fromOverview = str(overview.problem_statement, 2500);
  if (fromOverview) return fromOverview;
  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;
  const fromLit = str(lit.problem_statement ?? lit.mission_problem ?? lit.dominant_mission_reading);
  const raw = fromLit || str(result.executive_summary, 2000) || str(result.mission);
  return extractCoreProblemStatement(raw);
}

function evalScoresBlock(result: OrionResult): string {
  const summary = str((result as { output_summary_contract?: { conclusion_summary?: string } }).output_summary_contract?.conclusion_summary, 4000);
  if (summary) return summary;
  const nov = str(result.novelty || result.novelty_validation, 2500);
  if (nov && !/novelty realism|architecture stacking|gap coverage score|field saturation/i.test(nov)) {
    return nov;
  }
  const exec = str(result.executive_summary, 3000);
  if (exec) return exec;
  return "";
}

function stressBlock(result: OrionResult): string {
  const dedicated = str((result as { stress_testing_narrative?: string }).stress_testing_narrative, 2500);
  if (dedicated) return dedicated;
  const refl = str(result.reflection, 2000);
  if (refl && /stress|robust|ablation|sensitivity|ood/i.test(refl)) return refl;
  return "";
}

function benchmarkGovernance(result: OrionResult): string {
  const dedicated = str((result as { dataset_benchmark_narrative?: string }).dataset_benchmark_narrative, 3000);
  if (dedicated) return dedicated;
  const bench = result.benchmark_intelligence;
  const lines: string[] = [];
  if (bench?.mandatory_baselines?.length) {
    lines.push("Mandatory baselines:\n" + bench.mandatory_baselines.map((b) => `• ${b}`).join("\n"));
  }
  if (bench?.benchmark_risks?.length) {
    lines.push("Benchmark risks:\n" + bench.benchmark_risks.map((b) => `• ${b}`).join("\n"));
  }
  return lines.join("\n\n");
}

function deploymentRealism(result: OrionResult): string {
  const dedicated = str((result as { deployment_realism_narrative?: string }).deployment_realism_narrative, 3000);
  if (dedicated) return dedicated;
  return "";
}

function riskGovernance(result: OrionResult): string {
  const parts: string[] = [];
  const fail = str(result.failure_diagnostics, 3000);
  if (fail) parts.push(fail);
  const hall = str(result.hallucination_report, 2000);
  if (hall) parts.push(hall);
  const integrity = str(result.integrity_report, 2000);
  if (integrity) parts.push(integrity);
  return parts.join("\n\n");
}

function reproducibility(result: OrionResult): string {
  const dedicated = str((result as { reproducibility_narrative?: string }).reproducibility_narrative, 2500);
  if (dedicated) return dedicated;
  return "";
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
      body: (() => {
        const verdict = evalScoresBlock(result);
        const readiness = str(result.publication_readiness, 1500);
        const scoreDump =
          readiness && /novelty_score|feasibility_score|overall_score|score_breakdown/i.test(readiness);
        return [verdict, scoreDump ? "" : readiness].filter(Boolean).join("\n\n");
      })(),
    },
  ];
}

/** Full publication report sections for PDF export. */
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
      title: "4. Scientific Contribution & Novelty",
      body: buildNoveltyBlock(result),
    },
    {
      id: "literature",
      title: "5. Literature Review & Key Findings",
      body: buildLiteratureFindingsBlock(result, topic),
    },
    {
      id: "architecture",
      title: "6. Methodology & Technical Architecture",
      body: [str(result.plan, 8000), str(result.hypotheses, 5000)].filter(Boolean).join("\n\n"),
    },
    { id: "benchmark", title: "7. Benchmark Governance", body: benchmarkGovernance(result) },
    { id: "stress", title: "8. Stress Testing", body: stressBlock(result) },
    { id: "deployment", title: "9. Deployment Realism", body: deploymentRealism(result) },
    { id: "risk", title: "10. Risk Governance", body: riskGovernance(result) },
    { id: "repro", title: "11. Reproducibility", body: reproducibility(result) },
    {
      id: "verdict",
      title: "12. Scientific Verdict",
      body: (() => {
        const verdict = evalScoresBlock(result);
        const readiness = str(result.publication_readiness, 1500);
        const scoreDump =
          readiness && /novelty_score|feasibility_score|overall_score|score_breakdown/i.test(readiness);
        return [verdict, scoreDump ? "" : readiness].filter(Boolean).join("\n\n");
      })(),
    },
    {
      id: "references",
      title: "13. References",
      body: buildReferencesBlock(result),
    },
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
