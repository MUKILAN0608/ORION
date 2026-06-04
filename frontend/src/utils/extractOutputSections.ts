import type { OrionResult } from "../types/orion";
import { extractCoreProblemStatement } from "./researchBrief";
import { buildLiteratureFindingsBlock, buildNoveltyBlock, buildReferencesBlock } from "./literatureReport";
import { sanitizeResearchText } from "./sanitizeReport";

export type EnterpriseOutputSection = {
  id: string;
  title: string;
  body: string;
};

/** Universal governance — analytics / outputs tab (sections 8–14). */
const OUTPUTS_ANALYTICS_IDS = new Set([
  "benchmark_governance",
  "deployment_realism",
  "risk_assessment",
  "scientific_contribution",
  "future_scope",
  "final_summary",
  "reviewer_verdict",
]);

type EnterpriseReportContract = Record<string, string>;

function enterpriseContract(result: OrionResult): EnterpriseReportContract | null {
  const raw = (result as { enterprise_report_contract?: EnterpriseReportContract }).enterprise_report_contract;
  if (!raw || typeof raw !== "object") return null;
  return raw;
}

function domainAnalysisBlock(result: OrionResult, topic: string): string {
  const contract = enterpriseContract(result);
  if (contract?.domain_analysis?.trim()) return contract.domain_analysis;
  const physics = (result as { domain_physics_contract?: Record<string, unknown> }).domain_physics_contract;
  const lines: string[] = [missionIdentity(result, topic)];
  if (physics && typeof physics === "object") {
    for (const key of Object.keys(physics)) {
      if (!key.startsWith("core_")) continue;
      const val = physics[key];
      if (Array.isArray(val) && val.length) {
        lines.push(`**${key.replace(/_/g, " ")}:** ${val.slice(0, 4).join("; ")}`);
      }
    }
  }
  return lines.join("\n\n");
}

function existingResearchLandscapeBlock(result: OrionResult): string {
  const contract = enterpriseContract(result);
  if (contract?.existing_research_landscape?.trim()) return contract.existing_research_landscape;
  const landscape = (result as { literature_landscape?: Record<string, unknown> }).literature_landscape;
  if (!landscape || typeof landscape !== "object") return "";
  const lines: string[] = [];
  for (const [key, label] of [
    ["scientific_trends", "Scientific trends"],
    ["dominant_methodologies", "Dominant methodologies"],
    ["benchmark_evolution", "Benchmark evolution"],
    ["deployment_ecosystems", "Deployment ecosystems"],
    ["operational_bottlenecks", "Operational bottlenecks"],
  ] as const) {
    const vals = landscape[key];
    if (Array.isArray(vals) && vals.length) {
      lines.push(`${label}:\n${vals.slice(0, 6).map((v) => `• ${String(v)}`).join("\n")}`);
    }
  }
  const consensus = str(landscape.literature_consensus, 2000);
  if (consensus) lines.push(`Literature consensus: ${consensus}`);
  return lines.join("\n\n");
}

function literatureIntelligenceBlock(result: OrionResult, topic: string): string {
  const contract = enterpriseContract(result);
  if (contract?.literature_intelligence?.trim()) return contract.literature_intelligence;
  return buildLiteratureFindingsBlock(result, topic);
}

function proposedMethodologyBlock(result: OrionResult): string {
  const contract = enterpriseContract(result);
  if (contract?.proposed_methodology?.trim()) return contract.proposed_methodology;
  return [str(result.plan, 8000), str(result.hypotheses, 5000)].filter(Boolean).join("\n\n");
}

function futureScopeBlock(result: OrionResult): string {
  const contract = enterpriseContract(result);
  if (contract?.future_scope?.trim()) return contract.future_scope;
  const refl = str(result.reflection, 2500);
  if (refl && !/stress|robust|ablation/i.test(refl)) return refl;
  return "";
}

function finalSummaryBlock(result: OrionResult): string {
  const contract = enterpriseContract(result);
  if (contract?.final_summary?.trim()) return contract.final_summary;
  return evalScoresBlock(result);
}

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

function reviewerVerdictBlock(result: OrionResult): string {
  const contract = enterpriseContract(result);
  if (contract?.reviewer_verdict?.trim()) return contract.reviewer_verdict;
  const readiness = str(result.publication_readiness, 1500);
  const scoreDump =
    readiness && /novelty_score|feasibility_score|overall_score|score_breakdown/i.test(readiness);
  return scoreDump ? "" : readiness;
}

function governanceSectionDefs(result: OrionResult): EnterpriseOutputSection[] {
  const contract = enterpriseContract(result);
  if (contract) {
    const mapped: EnterpriseOutputSection[] = [
      { id: "benchmark_governance", title: "8. Benchmark Governance", body: contract.benchmark_governance || benchmarkGovernance(result) },
      { id: "deployment_realism", title: "9. Deployment Realism", body: contract.deployment_realism || deploymentRealism(result) },
      { id: "risk_assessment", title: "10. Risk Assessment", body: contract.risk_assessment || riskGovernance(result) },
      { id: "scientific_contribution", title: "11. Scientific Contribution", body: contract.scientific_contribution || buildNoveltyBlock(result) },
      { id: "future_scope", title: "12. Future Scope", body: contract.future_scope || futureScopeBlock(result) },
      { id: "final_summary", title: "13. Final Summary", body: contract.final_summary || finalSummaryBlock(result) },
      { id: "reviewer_verdict", title: "14. Reviewer Verdict", body: contract.reviewer_verdict || reviewerVerdictBlock(result) },
    ];
    return mapped;
  }
  return [
    { id: "benchmark_governance", title: "8. Benchmark Governance", body: benchmarkGovernance(result) },
    { id: "deployment_realism", title: "9. Deployment Realism", body: deploymentRealism(result) },
    { id: "risk_assessment", title: "10. Risk Assessment", body: riskGovernance(result) },
    { id: "scientific_contribution", title: "11. Scientific Contribution", body: buildNoveltyBlock(result) },
    { id: "future_scope", title: "12. Future Scope", body: futureScopeBlock(result) },
    { id: "final_summary", title: "13. Final Summary", body: finalSummaryBlock(result) },
    { id: "reviewer_verdict", title: "14. Reviewer Verdict", body: reviewerVerdictBlock(result) },
  ];
}

/** Full enterprise report — Universal Scientific Governance (14 sections). */
export function buildFullReportOutputSections(
  result: OrionResult,
  topic: string
): EnterpriseOutputSection[] {
  const contract = enterpriseContract(result);
  const defs: EnterpriseOutputSection[] = [
    {
      id: "executive_summary",
      title: "1. Executive Summary",
      body: contract?.executive_summary || str(result.executive_summary || result.structured_synthesis, 4000),
    },
    {
      id: "problem_definition",
      title: "2. Problem Definition",
      body: contract?.problem_definition || problemDefinition(result),
    },
    {
      id: "domain_analysis",
      title: "3. Domain Analysis",
      body: domainAnalysisBlock(result, topic),
    },
    {
      id: "existing_research_landscape",
      title: "4. Existing Research Landscape",
      body: contract?.existing_research_landscape || existingResearchLandscapeBlock(result),
    },
    {
      id: "literature_intelligence",
      title: "5. Literature Intelligence",
      body: literatureIntelligenceBlock(result, topic),
    },
    {
      id: "research_gap",
      title: "6. Research Gap",
      body: contract?.research_gap || str(result.gap_dossier || result.gap, 10000),
    },
    {
      id: "proposed_methodology",
      title: "7. Proposed Methodology",
      body: proposedMethodologyBlock(result),
    },
    {
      id: "benchmark_governance",
      title: "8. Benchmark Governance",
      body: contract?.benchmark_governance || benchmarkGovernance(result),
    },
    {
      id: "deployment_realism",
      title: "9. Deployment Realism",
      body: contract?.deployment_realism || deploymentRealism(result),
    },
    {
      id: "risk_assessment",
      title: "10. Risk Assessment",
      body: contract?.risk_assessment || riskGovernance(result),
    },
    {
      id: "scientific_contribution",
      title: "11. Scientific Contribution",
      body: contract?.scientific_contribution || buildNoveltyBlock(result),
    },
    {
      id: "future_scope",
      title: "12. Future Scope",
      body: contract?.future_scope || futureScopeBlock(result),
    },
    {
      id: "final_summary",
      title: "13. Final Summary",
      body: contract?.final_summary || finalSummaryBlock(result),
    },
    {
      id: "reviewer_verdict",
      title: "14. Reviewer Verdict",
      body: contract?.reviewer_verdict || reviewerVerdictBlock(result) || evalScoresBlock(result),
    },
  ];

  const seen = new Set<string>();
  return defs.filter((s) => {
    const body = s.body.trim();
    if (!body) return false;
    const key = body.slice(0, 200);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

/** Outputs tab: sections 7–11 only. */
export function buildEnterpriseOutputSections(result: OrionResult): EnterpriseOutputSection[] {
  const sections = governanceSectionDefs(result).filter((s) => s.body.trim().length > 0);
  if (sections.length > 0) return sections;

  const synth = str(result.structured_synthesis || result.executive_summary, 4000);
  if (synth) return [{ id: "reviewer_verdict", title: "14. Reviewer Verdict", body: synth }];
  return [];
}

/** Analytics tab: sections 7–11. */
export function buildAnalyticsOutputSections(result: OrionResult): EnterpriseOutputSection[] {
  return buildEnterpriseOutputSections(result).filter((s) => OUTPUTS_ANALYTICS_IDS.has(s.id));
}
