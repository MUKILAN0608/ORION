import type { LiteratureRef, OrionResult } from "../types/orion";

export type MetricCard = {
  label: string;
  value: string;
  variant?: "" | "warn" | "danger";
};

export function buildAnalyticsMetrics(
  result: OrionResult | null,
  refCount: number
): MetricCard[] {
  if (!result) return [];

  const metrics: MetricCard[] = [];
  const lit = (result.literature_intelligence || {}) as Record<string, unknown>;

  const sat = lit.research_saturation_estimate;
  if (sat != null && sat !== "") {
    metrics.push({
      label: "Research saturation",
      value: typeof sat === "number" ? sat.toFixed(2) : String(sat),
    });
  }

  if (result.semantic_consistency_signal) {
    const v = String(result.semantic_consistency_signal);
    metrics.push({
      label: "Semantic consistency",
      value: v.length > 24 ? `${v.slice(0, 24)}…` : v,
    });
  }

  if (result.novelty_validation) {
    const v = String(result.novelty_validation);
    metrics.push({
      label: "Novelty validation",
      value: v.length > 24 ? `${v.slice(0, 24)}…` : v,
    });
  }

  if (result.hallucination_report) {
    metrics.push({
      label: "Hallucination scan",
      value: "Review required",
      variant: "warn",
    });
  }

  if (result.publication_readiness) {
    const v = String(result.publication_readiness);
    metrics.push({
      label: "Publication readiness",
      value: v.length > 20 ? `${v.slice(0, 20)}…` : v,
    });
  }

  metrics.push({ label: "References indexed", value: String(refCount) });

  const total = result.profiling?.stage_seconds?.total;
  if (total != null) {
    metrics.push({
      label: "Pipeline duration (s)",
      value: Number(total).toFixed(1),
    });
  }

  const warnings = result.research_pipeline_warnings?.length ?? 0;
  if (warnings > 0) {
    metrics.push({
      label: "Pipeline warnings",
      value: String(warnings),
      variant: warnings > 2 ? "warn" : "",
    });
  }

  return metrics;
}

export type GraphNode = {
  id: string;
  label: string;
  x: number;
  y: number;
  hypothesis?: boolean;
  contradiction?: boolean;
};

export function referencesToGraphNodes(refs: LiteratureRef[]): GraphNode[] {
  if (!refs.length) return [];
  const cols = Math.min(4, Math.max(2, Math.ceil(Math.sqrt(refs.length))));
  return refs.slice(0, Math.min(refs.length, 80)).map((r, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const label = (r.title || "Untitled").slice(0, 36);
    const methodology = String(r.methodology || "").toLowerCase();
    return {
      id: `ref-${i}`,
      label: label + (label.length >= 36 ? "…" : ""),
      x: 8 + col * (84 / cols),
      y: 12 + row * 22,
      hypothesis: methodology.includes("hypothesis"),
      contradiction:
        methodology.includes("contradict") ||
        String(r.benchmark_importance || "").toLowerCase().includes("risk"),
    };
  });
}

export function profilingStages(
  result: OrionResult | null
): Array<{ id: string; label: string; seconds?: number }> {
  const stages = result?.profiling?.stage_seconds;
  if (!stages) return [];
  return Object.entries(stages)
    .filter(([k]) => k !== "total")
    .map(([k, v]) => ({
      id: k,
      label: k.replace(/_/g, " "),
      seconds: typeof v === "number" ? v : Number(v),
    }));
}
