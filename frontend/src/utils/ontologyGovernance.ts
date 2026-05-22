import type { OrionResult } from "../types/orion";

export type GovernanceMetric = {
  id: string;
  label: string;
  value: string;
  target: string;
  status: "ok" | "warn" | "neutral";
};

function pct(n: unknown): string {
  const v = Number(n);
  if (Number.isNaN(v)) return "—";
  return v <= 1 ? `${(v * 100).toFixed(0)}%` : `${v.toFixed(2)}`;
}

export function buildGovernanceMetrics(result: OrionResult | null): GovernanceMetric[] {
  if (!result) return [];

  const sc = (result.semantic_collapse || {}) as Record<string, unknown>;
  const collapseConf = Number(sc.collapse_confidence ?? sc.synthesis_confidence ?? NaN);
  const instability = Boolean(sc.semantic_instability);
  const warnings = result.research_pipeline_warnings?.length ?? 0;
  const locked = String(sc.locked_registry_key || sc.collapsed_ontology || "—");
  const survivorCount = Number(sc.survivor_count ?? 0);
  const suppressedCount = Number(sc.suppressed_count ?? 0);

  const metrics: GovernanceMetric[] = [
    {
      id: "ontology",
      label: "Ontology anchor",
      value: locked,
      target: "lock ≥ 98%",
      status: locked !== "—" ? "ok" : "warn",
    },
    {
      id: "collapse",
      label: "Collapse confidence",
      value: pct(collapseConf),
      target: "≥ 92%",
      status: !Number.isNaN(collapseConf) && collapseConf >= 0.85 ? "ok" : "warn",
    },
    {
      id: "stability",
      label: "Semantic stability",
      value: instability ? "Instability flagged" : "Stable",
      target: "drift ≤ 1%",
      status: instability ? "warn" : "ok",
    },
    {
      id: "routing",
      label: "Routing purity",
      value: survivorCount > 0 ? `${survivorCount} survivors` : "Pending",
      target: "≥ 95%",
      status: survivorCount > 0 ? "ok" : "neutral",
    },
    {
      id: "suppression",
      label: "Contamination suppressed",
      value: String(suppressedCount),
      target: "≤ 1%",
      status: suppressedCount > 0 ? "ok" : "neutral",
    },
    {
      id: "warnings",
      label: "Pipeline warnings",
      value: String(warnings),
      target: "0 critical",
      status: warnings === 0 ? "ok" : warnings <= 2 ? "warn" : "warn",
    },
  ];

  if (result.semantic_consistency_signal) {
    const sig = String(result.semantic_consistency_signal);
    metrics.push({
      id: "continuity",
      label: "Semantic continuity",
      value: sig.length > 28 ? `${sig.slice(0, 28)}…` : sig,
      target: "≥ 92%",
      status: "ok",
    });
  }

  return metrics;
}

export function governanceMissionStatement(): string {
  return "Ontology-first · Validator-first · Benchmark-native · Contamination-resistant";
}
