import { useMemo } from "react";
import {
  Bar,
  BarChart,
  Cell,
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { OrionResult } from "../../types/orion";

const CHART_COLORS = ["#6366f1", "#22d3ee", "#34d399", "#fbbf24", "#fb7185", "#a78bfa"];

type Props = {
  result: OrionResult | null;
  topic: string;
  loading: boolean;
};

function scoreFromEvaluation(result: OrionResult | null): { name: string; score: number }[] {
  const ev = result?.evaluation;
  if (!ev || typeof ev !== "string") {
    const o = (ev || {}) as Record<string, unknown>;
    const breakdown = (o.score_breakdown || o.breakdown) as Record<string, number> | undefined;
    if (breakdown) {
      return Object.entries(breakdown)
        .slice(0, 6)
        .map(([name, score]) => ({
          name: name.replace(/_/g, " ").slice(0, 18),
          score: typeof score === "number" ? Math.min(1, Math.max(0, score)) : 0.5,
        }));
    }
    const keys = ["feasibility_score", "novelty_score", "scientific_rigor_score", "overall_score"];
    return keys
      .filter((k) => o[k] != null)
      .map((k) => ({
        name: k.replace(/_/g, " ").replace(/ score/i, ""),
        score: Math.min(1, Number(o[k]) || 0),
      }));
  }
  return [];
}

function stressRadarData(result: OrionResult | null) {
  const text = [
    result?.failure_diagnostics,
    typeof result?.evaluation === "object" ? JSON.stringify(result.evaluation) : "",
    result?.reflection,
  ]
    .join(" ")
    .toLowerCase();
  const dims = [
    { subject: "OOD", key: "ood" },
    { subject: "Robustness", key: "robust" },
    { subject: "Noise", key: "noise" },
    { subject: "Shift", key: "shift" },
    { subject: "Failure modes", key: "failure" },
  ];
  return dims.map((d) => ({
    subject: d.subject,
    value: text.includes(d.key) ? 0.88 : 0.32,
  }));
}

function deploymentBars(result: OrionResult | null) {
  const plan = String(result?.plan || result?.integrity_report || "").toLowerCase();
  const checks = [
    { name: "Latency budget", hit: /latency|p95|p50|ms\b/.test(plan) },
    { name: "Compute", hit: /compute|gpu|flops|budget/.test(plan) },
    { name: "Memory", hit: /memory|ram|footprint/.test(plan) },
    { name: "Edge / FPS", hit: /edge|jetson|fps|throughput/.test(plan) },
    { name: "Quantization", hit: /int8|fp16|quantiz/.test(plan) },
  ];
  return checks.map((c) => ({ name: c.name, value: c.hit ? 1 : 0.25 }));
}

function riskBars(result: OrionResult | null) {
  const w = result?.research_pipeline_warnings || [];
  const cats = [
    { name: "Technical", n: w.filter((x) => /governance|ontology|benchmark/i.test(x)).length },
    { name: "Literature", n: w.filter((x) => /literature|refs|corpus/i.test(x)).length },
    { name: "Deployment", n: w.filter((x) => /deploy|compute|latency/i.test(x)).length },
    { name: "Integrity", n: w.filter((x) => /hallucin|integrity|contradiction/i.test(x)).length },
  ];
  const max = Math.max(1, ...cats.map((c) => c.n));
  return cats.map((c) => ({ name: c.name, value: c.n / max || 0.15 }));
}

function reproChecklist(result: OrionResult | null) {
  const blob = `${result?.plan || ""} ${result?.reflection || ""}`.toLowerCase();
  return [
    { name: "Seeds", ok: /seed/.test(blob) },
    { name: "Artifacts", ok: /artifact|release/.test(blob) },
    { name: "Versioning", ok: /version|git/.test(blob) },
    { name: "Datasets", ok: /dataset|corpus/.test(blob) },
    { name: "Environment", ok: /environment|docker|conda/.test(blob) },
  ].map((c) => ({ name: c.name, value: c.ok ? 1 : 0.2 }));
}

export function AnalyticsDashboard({ result, topic, loading }: Props) {
  const dashboard = result?.dashboard_contract;
  const radarData = useMemo(
    () => (dashboard?.radar?.length ? dashboard.radar : stressRadarData(result)),
    [dashboard?.radar, result]
  );
  const benchmarkData = useMemo(
    () => (dashboard?.benchmark_bars?.length ? dashboard.benchmark_bars : deploymentBars(result)),
    [dashboard?.benchmark_bars, result]
  );
  const heatmapData = useMemo(
    () => (dashboard?.gap_heatmap?.length ? dashboard.gap_heatmap : riskBars(result)),
    [dashboard?.gap_heatmap, result]
  );
  const fallbackScores = useMemo(() => scoreFromEvaluation(result), [result]);
  const kpis = dashboard?.kpis?.length
    ? dashboard.kpis
    : fallbackScores.map((item, index) => ({
        id: `score-${index}`,
        label: item.name,
        value: item.score,
      }));
  const methodologyComplexity = dashboard?.methodology_complexity ?? 0.45;

  return (
    <div className="ox-analytics-dash ox-analytics-enterprise">
      <header className="ox-analytics-hero ox-analytics-hero-center">
        <p className="ox-analytics-eyebrow">Executive research analytics</p>
        <h2 className="ox-analytics-topic">{topic || "Research mission"}</h2>
        <p className="ox-analytics-desc">
          KPI-driven scientific readiness, deployment posture, and gap severity for the active mission.
        </p>
        {loading && <span className="ox-badge ox-badge-running">Updating</span>}
      </header>

      {!result ? (
        <p className="ox-empty-hint ox-empty-center">Complete a research run to view KPI analytics.</p>
      ) : (
        <>
          <section className="ox-kpi-grid">
            {kpis.slice(0, 5).map((kpi) => (
              <article key={kpi.id} className="ox-kpi-card">
                <span className="ox-kpi-label">{kpi.label}</span>
                <strong className="ox-kpi-value">{Math.round((kpi.value || 0) * 100)}%</strong>
              </article>
            ))}
          </section>

          <section className="ox-analytics-grid">
            <article className="ox-analytics-panel">
              <div className="ox-analytics-panel-head">
                <h3>Scientific readiness radar</h3>
              </div>
              <ResponsiveContainer width="100%" height={280}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="var(--ox-border-strong)" />
                  <PolarAngleAxis dataKey="subject" tick={{ fontSize: 10, fill: "var(--ox-text-muted)" }} />
                  <Radar dataKey="value" stroke="#22d3ee" fill="#22d3ee" fillOpacity={0.32} />
                  <Tooltip />
                </RadarChart>
              </ResponsiveContainer>
            </article>

            <article className="ox-analytics-panel">
              <div className="ox-analytics-panel-head">
                <h3>Benchmark comparison</h3>
              </div>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={benchmarkData}>
                  <XAxis dataKey="name" tick={{ fontSize: 10 }} />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                    {benchmarkData.map((_, i) => (
                      <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </article>

            <article className="ox-analytics-panel">
              <div className="ox-analytics-panel-head">
                <h3>Gap severity heatmap</h3>
              </div>
              <div className="ox-heatmap-grid">
                {heatmapData.map((item) => (
                  <div key={item.label} className="ox-heatmap-card">
                    <span>{item.label}</span>
                    <strong>{Math.round((item.value || 0) * 100)}%</strong>
                  </div>
                ))}
              </div>
            </article>

            <article className="ox-analytics-panel">
              <div className="ox-analytics-panel-head">
                <h3>Deployment posture</h3>
              </div>
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={deploymentBars(result)} layout="vertical" margin={{ left: 8, right: 16 }}>
                  <XAxis type="number" domain={[0, 1]} hide />
                  <YAxis type="category" dataKey="name" width={92} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="value" radius={[0, 8, 8, 0]}>
                    {deploymentBars(result).map((_, i) => (
                      <Cell key={i} fill={CHART_COLORS[(i + 1) % CHART_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </article>

            <article className="ox-analytics-panel">
              <div className="ox-analytics-panel-head">
                <h3>Methodology complexity</h3>
              </div>
              <div className="ox-methodology-complexity-card">
                <strong>{Math.round(methodologyComplexity * 100)}%</strong>
                <span>Complexity maturity</span>
                <p>
                  Captures how much the methodology covers data acquisition, reasoning, calibration,
                  deployment coordination, OOD handling, and failure analysis.
                </p>
              </div>
            </article>
          </section>
        </>
      )}
    </div>
  );
}
