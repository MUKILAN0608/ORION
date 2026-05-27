import type { OrionResult } from '../types/orion';

export type OverviewViewModel = {
  topic: string;
  problemStatement: string;
  domainClassification: string;
  constraints: string[];
  researchGap: string;
  objectives: string[];
};

export type AnalyticsViewModel = {
  benchmarkFamilies: string[];
  deploymentFamilies: string[];
  riskSignals: string[];
  readiness: string;
};

export type LiteratureViewModel = {
  nodes: Array<{ id: string; label: string; cluster?: string; year?: string }>;
  edges: Array<{ source: string; target: string; weight?: number }>;
  references: Array<Record<string, unknown>>;
};

export type MethodologyViewModel = {
  steps: Array<{ title: string; detail: string; evidenceIds?: string[] }>;
  benchmarkFamilies: string[];
  deploymentFamilies: string[];
};

export type OutputsViewModel = {
  conclusion: string;
  impact: string;
  deploymentReadiness: string;
  risk: string;
  futureScope: string;
  commercialization: string;
};

export type OrionViewModels = {
  overview: OverviewViewModel;
  analytics: AnalyticsViewModel;
  literature: LiteratureViewModel;
  methodology: MethodologyViewModel;
  outputs: OutputsViewModel;
};

function asString(value: unknown, fallback = ''): string {
  return typeof value === 'string' ? value : fallback;
}

function asStringList(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return value.map((item) => asString(item)).filter(Boolean);
}

export function buildOrionViewModels(result: OrionResult): OrionViewModels {
  const overview = (result.overview_contract || {}) as Record<string, unknown>;
  const output = (result.output_summary_contract || {}) as Record<string, unknown>;
  const gap = (result.research_gap_contract || {}) as Record<string, unknown>;
  const methodology = (result.methodology_blueprint || {}) as Record<string, unknown>;
  const dashboard = (result.dashboard_contract || {}) as Record<string, unknown>;
  const graph = (result.literature_graph || {}) as Record<string, unknown>;
  const nodes = Array.isArray(graph.nodes) ? graph.nodes : [];
  const edges = Array.isArray(graph.edges) ? graph.edges : [];

  return {
    overview: {
      topic: asString(overview.topic, result.topic || ''),
      problemStatement: asString(overview.problem_statement),
      domainClassification:
        typeof overview.domain_classification === 'string'
          ? overview.domain_classification
          : [
              asString((overview.domain_classification as Record<string, unknown> | undefined)?.primary_domain),
              asString((overview.domain_classification as Record<string, unknown> | undefined)?.subdomain),
            ]
              .filter(Boolean)
              .join(' · '),
      constraints: asStringList(overview.constraints),
      researchGap: asString(overview.research_gap || gap.summary),
      objectives: asStringList(overview.objectives),
    },
    analytics: {
      benchmarkFamilies: asStringList(dashboard.benchmark_families),
      deploymentFamilies: asStringList(dashboard.deployment_families),
      riskSignals: asStringList(dashboard.risk_signals),
      readiness: asString(dashboard.readiness),
    },
    literature: {
      nodes: nodes.map((node, index) => {
        const row = node as Record<string, unknown>;
        return {
          id: asString(row.id, `node-${index}`),
          label: asString(row.label || row.title),
          cluster: asString(row.cluster),
          year: asString(row.year),
        };
      }),
      edges: edges.map((edge) => {
        const row = edge as Record<string, unknown>;
        return {
          source: asString(row.source),
          target: asString(row.target),
          weight: typeof row.weight === 'number' ? row.weight : undefined,
        };
      }),
      references: (result.ranked_references || []) as Array<Record<string, unknown>>,
    },
    methodology: {
      steps: (Array.isArray(methodology.steps) ? methodology.steps : []).map((step) => {
        const row = step as Record<string, unknown>;
        return {
          title: asString(row.title),
          detail: asString(row.detail || row.description),
          evidenceIds: asStringList(row.evidence_ids),
        };
      }),
      benchmarkFamilies: asStringList(methodology.benchmark_families),
      deploymentFamilies: asStringList(methodology.deployment_families),
    },
    outputs: {
      conclusion: asString(output.conclusion_summary || output.conclusion),
      impact: asString(output.scientific_impact || output.impact),
      deploymentReadiness: asString(output.deployment_readiness),
      risk: asString(output.risk_outlook || output.risk),
      futureScope: asString(output.future_scope),
      commercialization: asString(output.commercialization_potential || output.commercialization),
    },
  };
}
