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
import { buildAnalyticsOutputSections } from "../../utils/extractOutputSections";
import { FormattedResearchText } from "./FormattedResearchText";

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
  const sections = useMemo(
    () => (result ? buildAnalyticsOutputSections(result) : []),
    [result]
  );

  const verdictScores = useMemo(() => scoreFromEvaluation(result), [result]);
  const stressData = useMemo(() => stressRadarData(result), [result]);
  const deployData = useMemo(() => deploymentBars(result), [result]);
  const riskData = useMemo(() => riskBars(result), [result]);
  const reproData = useMemo(() => reproChecklist(result), [result]);

  const chartForSection = (id: string) => {
    switch (id) {
      case "stress":
        return (
          <ResponsiveContainer width="100%" height={200}>
            <RadarChart data={stressData}>
              <PolarGrid stroke="var(--ox-border-strong)" />
              <PolarAngleAxis dataKey="subject" tick={{ fontSize: 9, fill: "var(--ox-text-muted)" }} />
              <Radar dataKey="value" stroke="#22d3ee" fill="#22d3ee" fillOpacity={0.35} />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        );
      case "deployment":
        return (
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={deployData} layout="vertical" margin={{ left: 8, right: 16 }}>
              <XAxis type="number" domain={[0, 1]} hide />
              <YAxis type="category" dataKey="name" width={88} tick={{ fontSize: 9 }} />
              <Tooltip />
              <Bar dataKey="value" radius={[0, 8, 8, 0]}>
                {deployData.map((_, i) => (
                  <Cell key={i} fill={CHART_COLORS[i % CHART_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        );
      case "risk":
        return (
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={riskData}>
              <XAxis dataKey="name" tick={{ fontSize: 9 }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 9 }} />
              <Tooltip />
              <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                {riskData.map((_, i) => (
                  <Cell key={i} fill={CHART_COLORS[(i + 2) % CHART_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        );
      case "repro":
        return (
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={reproData}>
              <XAxis dataKey="name" tick={{ fontSize: 9 }} />
              <YAxis domain={[0, 1]} hide />
              <Tooltip />
              <Bar dataKey="value" radius={[8, 8, 0, 0]}>
                {reproData.map((_, i) => (
                  <Cell key={i} fill={reproData[i].value > 0.5 ? "#34d399" : "#475569"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        );
      case "verdict":
        return verdictScores.length > 0 ? (
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={verdictScores} layout="vertical" margin={{ left: 4, right: 12 }}>
              <XAxis type="number" domain={[0, 1]} tick={{ fontSize: 9 }} />
              <YAxis type="category" dataKey="name" width={100} tick={{ fontSize: 9 }} />
              <Tooltip />
              <Bar dataKey="score" fill="#6366f1" radius={[0, 8, 8, 0]} />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p className="ox-analytics-chart-fallback">Scores populate when evaluation completes.</p>
        );
      default:
        return null;
    }
  };

  return (
    <div className="ox-analytics-dash ox-analytics-governance">
      <header className="ox-analytics-hero ox-analytics-hero-center">
        <p className="ox-analytics-eyebrow">Governance analytics</p>
        <h2 className="ox-analytics-topic">{topic || "Research mission"}</h2>
        <p className="ox-analytics-desc">
          Stress testing, deployment realism, risk, reproducibility, and scientific verdict — system-wide.
        </p>
        {loading && <span className="ox-badge ox-badge-running">Updating</span>}
      </header>

      {!result ? (
        <p className="ox-empty-hint ox-empty-center">Complete a research run to view governance analytics.</p>
      ) : sections.length === 0 ? (
        <p className="ox-empty-hint ox-empty-center">Governance sections will populate as the pipeline finishes.</p>
      ) : (
        <div className="ox-analytics-governance-grid">
          {sections.map((sec) => (
            <article key={sec.id} className="ox-analytics-gov-card">
              <h3 className="ox-analytics-gov-title">{sec.title}</h3>
              <div className="ox-analytics-gov-chart">{chartForSection(sec.id)}</div>
              <div className="ox-analytics-gov-body">
                <FormattedResearchText text={sec.body} className="ox-analytics-gov-text" />
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
