import type { LiteratureRef, OrionResult } from "../types/orion";

const MAX_REFS = 120;
const MAX_TEXT = 12_000;

function trimText(s: unknown, max = MAX_TEXT): string | undefined {
  if (typeof s !== "string" || !s.trim()) return undefined;
  const t = s.trim();
  return t.length > max ? `${t.slice(0, max)}…` : t;
}

function slimRef(r: LiteratureRef): LiteratureRef {
  return {
    title: r.title,
    year: r.year,
    published: r.published,
    citations: r.citations,
    relevance_score: r.relevance_score,
    methodology_family: r.methodology_family,
    methodology: r.methodology ? String(r.methodology).slice(0, 200) : undefined,
    domain_alignment: r.domain_alignment,
    url: r.url,
    mentioned_datasets: (r.mentioned_datasets || []).slice(0, 2),
    reported_metrics: (r.reported_metrics || []).slice(0, 4),
  };
}

/** Shrink pipeline payload for sessionStorage (avoids quota errors). */
export function compactOrionResult(result: OrionResult): OrionResult {
  const ranked = (result.ranked_references || []).slice(0, MAX_REFS).map(slimRef);
  const lit = (result.literature_references || []).slice(0, MAX_REFS).map(slimRef);
  const litIntel = result.literature_intelligence;
  const slimIntel =
    litIntel && typeof litIntel === "object"
      ? {
          research_saturation_estimate: (litIntel as Record<string, unknown>).research_saturation_estimate,
          gap_summary: trimText((litIntel as Record<string, unknown>).gap_summary, 2000),
          research_gap: trimText((litIntel as Record<string, unknown>).research_gap, 2000),
        }
      : litIntel;

  return {
    topic: trimText((result as { topic?: string }).topic, 300),
    mission: trimText(result.mission, 500),
    executive_summary: trimText(result.executive_summary),
    structured_synthesis: trimText(result.structured_synthesis),
    formatted_report: trimText(result.formatted_report, 24_000),
    final_report: trimText(result.final_report, 24_000),
    research_proposal_markdown: trimText(result.research_proposal_markdown, 24_000),
    gap_dossier: trimText((result as { gap_dossier?: string }).gap_dossier),
    plan: trimText((result as { plan?: string }).plan, 8000),
    research_gap_contract: result.research_gap_contract,
    methodology_blueprint: result.methodology_blueprint,
    references_section: trimText((result as { references_section?: string }).references_section, 8000),
    literature_graph: result.literature_graph,
    literature_landscape: result.literature_landscape,
    dashboard_contract: result.dashboard_contract,
    overview_contract: result.overview_contract,
    output_summary_contract: result.output_summary_contract,
    domain_intelligence: result.domain_intelligence,
    benchmark_intelligence: result.benchmark_intelligence,
    execution_gate_halted: result.execution_gate_halted,
    novelty_validation: trimText(result.novelty_validation, 2000),
    novelty: trimText((result as { novelty?: string }).novelty, 2000),
    hypotheses: trimText(result.hypotheses, 4000),
    integrity_report: trimText(result.integrity_report, 3000),
    hallucination_report: trimText(result.hallucination_report, 2000),
    publication_readiness: trimText(result.publication_readiness, 1500),
    ranked_references: ranked,
    literature_references: lit.length ? lit : undefined,
    literature_intelligence: slimIntel as OrionResult["literature_intelligence"],
    research_pipeline_warnings: (result.research_pipeline_warnings || []).slice(0, 24),
    routed_domain_agents: result.routed_domain_agents?.slice(0, 12),
    profiling: result.profiling,
    distributed: result.distributed,
    semantic_consistency_signal: trimText(result.semantic_consistency_signal, 200),
    failure_diagnostics: trimText(result.failure_diagnostics, 1500),
  };
}
