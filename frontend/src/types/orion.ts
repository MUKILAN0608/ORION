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

export interface VNextJobStartResponse {
  job_id: string;
  status: "queued" | "running";
  topic?: string;
}

export interface VNextJobStatusResponse {
  job_id: string;
  status: "queued" | "running" | "completed" | "failed";
  topic?: string;
  progress_hint?: string;
  result?: OrionResult;
  error?: string;
  elapsed_seconds?: number;
}

export interface LiteratureRef {
  title?: string;
  venue?: string;
  journal?: string;
  publisher?: string;
  year?: string | number;
  published?: string;
  citations?: string | number;
  relevance_score?: number;
  methodology?: string;
  methodology_family?: string;
  methodology_group_id?: string;
  dominant_benchmark_family?: string;
  reported_metrics?: string[];
  mentioned_datasets?: string[];
  benchmark_importance?: string;
  domain_alignment?: string;
  novelty_role?: string;
  deployment_signals?: string[];
  credibility_score?: number;
  reproducibility_signal?: number;
  deployment_vague_only?: boolean;
  url?: string;
  operational_ecosystem_score?: number;
  scientific_contribution?: string;
  limitations?: string[];
  paper_review?: {
    title?: string;
    scientific_contribution?: string;
    core_methodology?: string;
    novelty?: string;
    strengths?: string[];
    limitations?: string[];
    deployment_weaknesses?: string[];
    benchmark_weaknesses?: string[];
    ood_weaknesses?: string[];
    scalability_weaknesses?: string[];
    reproducibility_risks?: string[];
    future_extensions?: string[];
    review_source?: "gemini_deep" | string;
    review_confidence?: number;
  };
  deep_review_source?: string;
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
  literature_intelligence?: {
    synthesis?: string;
    narrative?: string;
    deep_llm?: boolean;
    cross_paper_gaps?: string[];
    dominant_clusters?: string[];
    dominant_method_families?: string[];
    key_findings?: string[];
    operational_corpus_mean?: number;
    reviewed_paper_count?: number;
    [key: string]: unknown;
  };
  literature_references?: LiteratureRef[];
  references_section?: string;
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
  deployment_realism_narrative?: string;
  dataset_benchmark_narrative?: string;
  literature_review_narrative?: string;
  stress_testing_narrative?: string;
  reproducibility_narrative?: string;
  gap_dossier?: string;
  hypotheses?: string;
  evaluation?: Record<string, unknown> | string;
  reflection?: string;
  plan?: string;
  universal_governance?: Record<string, unknown>;
  universal_scientific_governance?: {
    version?: string;
    enabled?: boolean;
    domain_lock?: Record<string, string>;
  };
  ontology_audit?: {
    passed?: boolean;
    sections_audited?: number;
    violation_count?: number;
    violations?: Array<{ section?: string; detail?: string }>;
  };
  universal_core?: Record<string, unknown>;
  graph_intelligence?: string;
  semantic_collapse?: Record<string, unknown>;
  distributed?: { workflow_id?: string };
  domain_intelligence?: {
    canonical_family?: string;
    scientific_domain?: string;
    primary_domain?: string;
    secondary_domain?: string;
    subdomain?: string;
    application_domain?: string;
    subdomain_profile?: string;
    modality_labels?: string[];
    exact_keyword_hits?: string[];
    blocked_families?: string[];
    query_variants?: string[];
    routing_confidence?: number;
    routing_rationale?: string;
    ambiguity_flag?: boolean;
    ambiguity_reason?: string;
    top_family_candidates?: Array<{
      family?: string;
      scientific_domain?: string;
      matched_aliases?: string[];
      score?: number;
    }>;
  };
  domain_testing_contract?: {
    input_text?: string;
    resolved_family?: string;
    resolved_scientific_domain?: string;
    routing_confidence?: number;
    routing_rationale?: string;
    top_family_candidates?: Array<Record<string, unknown>>;
    matched_aliases?: string[];
    query_variants?: string[];
    blocked_families?: string[];
    ambiguity_flag?: boolean;
    ambiguity_reason?: string;
  };
  research_gap_contract?: {
    current_limitation?: string;
    operational_consequence?: string;
    scientific_weakness?: string;
    deployment_impact?: string;
    unresolved_challenge?: string;
    literature_failure_evidence?: string[];
    benchmark_limitations?: string[];
    severity_score?: number;
    summary?: string;
    visual_emphasis?: string;
  };
  methodology_blueprint?: {
    title?: string;
    diagram_title?: string;
    family?: string;
    steps?: Array<{
      id: string;
      title: string;
      subtitle?: string;
      description?: string;
      kind?: string;
      order?: number;
      inputs?: string[];
      outputs?: string[];
      checks?: string[];
      rationale?: string;
      failure_modes?: string[];
      literature_basis?: string[];
      validation_focus?: string[];
    }>;
    edges?: Array<{ source: string; target: string; label?: string }>;
    evaluation_checks?: string[];
    deployment_touchpoints?: string[];
    review_nodes?: string[];
    anchor_papers?: string[];
    plan_context?: string;
    design_principles?: string[];
    methodology_narrative?: string;
    problem_trace?: string[];
    constraint_trace?: string[];
    literature_alignment?: string[];
  };
  literature_graph?: {
    nodes?: Array<Record<string, unknown>>;
    edges?: Array<Record<string, unknown>>;
    cluster_count?: number;
    paper_count?: number;
    layout_hints?: {
      scale_mode?: string;
      avoid_overlap?: boolean;
      show_methodology_evolution?: boolean;
      show_temporal_lineage?: boolean;
      show_citation_influence?: boolean;
    };
  };
  power_tier_metrics?: {
    power_score?: number;
    power_tier?: string;
    domain_confidence?: number;
    operational_corpus_mean?: number;
    paper_review_coverage?: number;
    deep_llm_review_coverage?: number;
    deep_llm_reviewed_count?: number;
    deep_llm_model?: string;
    reference_count?: number;
  };
  deep_llm_review_telemetry?: {
    enabled?: boolean;
    model?: string;
    reviewed?: number;
    failed?: number;
  };
  domain_physics_contract?: Record<string, unknown>;
  enterprise_report_contract?: Record<string, string>;
  _domain_immutability_summary?: {
    passed?: boolean;
    domain_passed?: boolean;
    cluster_passed?: boolean;
    native_passed?: boolean;
    literature_contaminated?: number;
  };
  literature_landscape?: {
    scientific_trends?: string[];
    dominant_methodologies?: string[];
    benchmark_evolution?: string[];
    deployment_ecosystems?: string[];
    operational_bottlenecks?: string[];
    literature_consensus?: string;
    unresolved_challenges?: string[];
    paper_analysis?: Array<Record<string, unknown>>;
    methodology_gaps?: string[];
    benchmark_gaps?: string[];
    deployment_gaps?: string[];
    coverage_summary?: string;
  };
  dashboard_contract?: {
    kpis?: Array<{ id: string; label: string; value: number }>;
    radar?: Array<{ subject: string; value: number }>;
    benchmark_bars?: Array<{ name: string; value: number }>;
    gap_heatmap?: Array<{ label: string; value: number }>;
    methodology_complexity?: number;
    benchmark_families?: string[];
    deployment_families?: string[];
    risk_signals?: string[];
    readiness?: string;
  };
  overview_contract?: {
    topic?: string;
    problem_statement?: string;
    domain_classification?: Record<string, string> | string;
    constraints?: string[];
    research_gap?: string;
    objectives?: string[];
  };
  output_summary_contract?: {
    conclusion_summary?: string;
    scientific_impact?: string;
    deployment_readiness?: number | string;
    risk_outlook?: number | string;
    future_scope?: string;
    commercialization_potential?: string;
  };
  evidence_ledger?: Record<string, unknown>;
  report_runtime?: {
    report_id?: string;
    workflow_id?: string;
    visibility_policy?: Record<string, unknown>;
  };
  publication_issues?: string[];
  [key: string]: unknown;
}

export type TabId =
  | "frontpage"
  | "dashboard"
  | "executive"
  | "literature"
  | "methodology"
  | "summary"
  | "export"
  | "diagnostics"
  | "publication";
