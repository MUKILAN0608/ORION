export type AgentMode = "hybrid" | "normal" | "powerful";

export interface VNextRunRequest {
  topic: string;
  constraints?: string;
  goals?: string;
  strict_domain_lock?: boolean;
  agent_mode?: AgentMode;
  selected_domains?: string[];
  user_id?: string;
}

export interface VNextRunResponse {
  status: "ok" | "error";
  result?: OrionResult;
  error?: string;
  elapsed_seconds?: number;
}

export interface LiteratureRef {
  title?: string;
  year?: string | number;
  published?: string;
  citations?: string | number;
  relevance_score?: number;
  methodology?: string;
  methodology_family?: string;
  methodology_group_id?: string;
  reported_metrics?: string[];
  mentioned_datasets?: string[];
  benchmark_importance?: string;
  domain_alignment?: string;
  url?: string;
}

export interface RefTableRow {
  title: string;
  year: string;
  citations: number;
  relevanceScore: number;
  methodology: string;
  benchmarkImportance: string;
  domainAlignment: string;
  url: string;
  cluster: string;
  connection: string;
  paperTopic: string;
  drawback: string;
}

export interface OrionResult {
  mission?: string;
  goals?: unknown;
  executive_summary?: string;
  ranked_references?: LiteratureRef[];
  literature_references?: LiteratureRef[];
  literature_intelligence?: Record<string, unknown>;
  benchmark_intelligence?: {
    mandatory_baselines?: string[];
    benchmark_risks?: string[];
  };
  profiling?: {
    stage_seconds?: Record<string, number>;
    memory_mb?: number;
    cpu_percent?: number;
    api_latency_seconds?: number;
  };
  research_pipeline_warnings?: string[];
  literature_recency_policy?: Record<string, unknown>;
  combined_constraints_profile?: unknown;
  structured_synthesis?: string;
  formatted_report?: string;
  final_report?: string;
  research_proposal_markdown?: string;
  routed_domain_agents?: string[];
  selected_domains?: string[];
  semantic_consistency_signal?: string;
  explainability_trace?: string;
  failure_diagnostics?: string;
  scientific_council?: string;
  integrity_report?: string;
  hallucination_report?: string;
  publication_readiness?: string;
  scopus_recommendations?: string;
  impact_estimate?: string;
  novelty_validation?: string;
  novelty?: string;
  gap_dossier?: string;
  hypotheses?: string;
  evaluation?: Record<string, unknown> | string;
  reflection?: string;
  plan?: string;
  universal_governance?: Record<string, unknown>;
  universal_core?: Record<string, unknown>;
  graph_intelligence?: string;
  semantic_collapse?: Record<string, unknown>;
  distributed?: { workflow_id?: string };
  [key: string]: unknown;
}

export type TabId =
  | "executive"
  | "literature"
  | "synthesis"
  | "runtime"
  | "benchmarks"
  | "diagnostics"
  | "agents"
  | "publication"
  | "constraints"
  | "recency";
