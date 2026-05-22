import { useMemo } from "react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { LiteratureRef, OrionResult } from "../../types/orion";
import { buildResearchBrief } from "../../utils/researchBrief";
import { buildClusterLabelMap } from "../../utils/clusterLabels";
import { clusterDisplayName, buildClusterSummaries } from "../../utils/literatureConnections";
import { refineProse } from "../../utils/refineText";
import { parseYear } from "../../utils/literatureGalaxyLayout";

const PALETTE = ["#6366f1", "#22d3ee", "#34d399", "#a78bfa", "#fbbf24", "#fb7185"];

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
  loading: boolean;
};

export function AnalyticsDashboard({ result, topic, refs, loading }: Props) {
  const brief = buildResearchBrief(result, topic);
  const labelMap = useMemo(() => buildClusterLabelMap(result), [result]);
  const novelty = refineProse(brief.noveltyNote, 600);

  const clusterData = useMemo(() => {
    return buildClusterSummaries(refs, labelMap)
      .slice(0, 8)
      .map((c) => ({
        name: c.name.length > 24 ? `${c.name.slice(0, 22)}…` : c.name,
        value: c.count,
      }));
  }, [refs, labelMap]);

  const relevanceBands = useMemo(() => {
    let high = 0;
    let mid = 0;
    let low = 0;
    for (const r of refs) {
      const rel = Number(r.relevance_score ?? 0);
      if (rel >= 0.75) high++;
      else if (rel >= 0.5) mid++;
      else low++;
    }
    return [
      { name: "High", value: high },
      { name: "Moderate", value: mid },
      { name: "Contextual", value: low },
    ].filter((d) => d.value > 0);
  }, [refs]);

  const yearTrend = useMemo(() => {
    const counts = new Map<number, number>();
    for (const r of refs) {
      const y = parseYear(r);
      counts.set(y, (counts.get(y) ?? 0) + 1);
    }
    return Array.from(counts.entries())
      .sort((a, b) => a[0] - b[0])
      .map(([year, count]) => ({ year: String(year), count }));
  }, [refs]);

  const citationBuckets = useMemo(() => {
    const buckets = [
      { name: "0–10", value: 0 },
      { name: "11–50", value: 0 },
      { name: "51–200", value: 0 },
      { name: "200+", value: 0 },
    ];
    for (const r of refs) {
      const c = parseInt(String(r.citations ?? "0"), 10) || 0;
      if (c <= 10) buckets[0].value++;
      else if (c <= 50) buckets[1].value++;
      else if (c <= 200) buckets[2].value++;
      else buckets[3].value++;
    }
    return buckets.filter((b) => b.value > 0);
  }, [refs]);

  const domainBars = useMemo(() => {
    const m = new Map<string, number>();
    for (const r of refs) {
      const rel = Number(r.relevance_score ?? 0);
      const k = rel >= 0.75 ? "High" : rel >= 0.5 ? "Moderate" : "Low";
      m.set(k, (m.get(k) ?? 0) + 1);
    }
    return [...m.entries()].map(([name, value]) => ({ name, value }));
  }, [refs]);

  const familySaturation = useMemo(() => {
    const m = new Map<string, number>();
    for (const r of refs) {
      const k = clusterDisplayName(r, labelMap);
      m.set(k, (m.get(k) ?? 0) + 1);
    }
    return [...m.entries()]
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6)
      .map(([name, value]) => ({
        name: name.length > 20 ? `${name.slice(0, 18)}…` : name,
        value,
      }));
  }, [refs, labelMap]);

  const relevanceByYear = useMemo(() => {
    const m = new Map<number, { sum: number; n: number }>();
    for (const r of refs) {
      const y = parseYear(r);
      const cur = m.get(y) ?? { sum: 0, n: 0 };
      cur.sum += Number(r.relevance_score ?? 0);
      cur.n += 1;
      m.set(y, cur);
    }
    return Array.from(m.entries())
      .sort((a, b) => a[0] - b[0])
      .map(([year, { sum, n }]) => ({
        year: String(year),
        avg: n ? Math.round((sum / n) * 100) / 100 : 0,
        count: n,
      }));
  }, [refs]);

  const highRelPct = useMemo(() => {
    if (!refs.length) return 0;
    const high = refs.filter((r) => Number(r.relevance_score ?? 0) >= 0.75).length;
    return Math.round((high / refs.length) * 100);
  }, [refs]);

  const yearSpan = useMemo(() => {
    if (!yearTrend.length) return "—";
    const ys = yearTrend.map((d) => parseInt(d.year, 10));
    return `${Math.min(...ys)}–${Math.max(...ys)}`;
  }, [yearTrend]);

  const avgRelevance = useMemo(() => {
    if (!refs.length) return "—";
    const s = refs.reduce((a, r) => a + Number(r.relevance_score ?? 0), 0);
    return (s / refs.length).toFixed(2);
  }, [refs]);

  const chart = (title: string, child: React.ReactNode, wide = false) => (
    <section className={`ox-analytics-chart-card ${wide ? "ox-analytics-chart-wide" : ""}`}>
      <h3>{title}</h3>
      {child}
    </section>
  );

  return (
    <div className="ox-analytics-dash ox-analytics-enterprise">
      <header className="ox-analytics-hero">
        <div>
          <p className="ox-analytics-eyebrow">Research analytics</p>
          <h2 className="ox-analytics-topic">{topic || "Research mission"}</h2>
          <p className="ox-analytics-desc">
            Corpus intelligence and novelty signals — topic-purified literature only.
          </p>
        </div>
        {loading && <span className="ox-badge ox-badge-running">Updating</span>}
      </header>

      <div className="ox-analytics-kpis ox-analytics-kpis-5">
        <div className="ox-analytics-kpi primary">
          <span className="val">{refs.length}</span>
          <span className="lbl">Indexed papers</span>
        </div>
        <div className="ox-analytics-kpi">
          <span className="val">{clusterData.length}</span>
          <span className="lbl">Method clusters</span>
        </div>
        <div className="ox-analytics-kpi">
          <span className="val">{highRelPct}%</span>
          <span className="lbl">High relevance</span>
        </div>
        <div className="ox-analytics-kpi">
          <span className="val">{avgRelevance}</span>
          <span className="lbl">Mean relevance</span>
        </div>
        <div className="ox-analytics-kpi">
          <span className="val">{yearSpan}</span>
          <span className="lbl">Publication span</span>
        </div>
      </div>

      {novelty && (
        <section className="ox-analytics-novelty-card">
          <h3>Novelty signal</h3>
          <p>{novelty}</p>
        </section>
      )}

      <div className="ox-analytics-grid-3x2">
        {chart(
          "Methodology clusters",
          clusterData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={clusterData} layout="vertical" margin={{ left: 4, right: 12 }}>
                <XAxis type="number" tick={{ fontSize: 10, fill: "var(--ox-text-muted)" }} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={100}
                  tick={{ fontSize: 9, fill: "var(--ox-text-secondary)" }}
                />
                <Tooltip />
                <Bar dataKey="value" fill="var(--ox-accent)" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">Awaiting indexed literature.</p>
          )
        )}
        {chart(
          "Relevance distribution",
          relevanceBands.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={relevanceBands}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={44}
                  outerRadius={72}
                >
                  {relevanceBands.map((_, i) => (
                    <Cell key={i} fill={PALETTE[i % PALETTE.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">No relevance data.</p>
          )
        )}
        {chart(
          "Publications by year",
          yearTrend.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={yearTrend}>
                <XAxis dataKey="year" tick={{ fontSize: 9 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 9 }} />
                <Tooltip />
                <Bar dataKey="count" fill="var(--ox-violet)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">Year distribution unavailable.</p>
          )
        )}
        {chart(
          "Citation impact bands",
          citationBuckets.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={citationBuckets}>
                <XAxis dataKey="name" tick={{ fontSize: 9 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 9 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#22d3ee" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">Citation data sparse.</p>
          )
        )}
        {chart(
          "Alignment tiers",
          domainBars.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={domainBars}>
                <XAxis dataKey="name" tick={{ fontSize: 9 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 9 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#34d399" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">—</p>
          )
        )}
        {chart(
          "Cluster saturation",
          familySaturation.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={familySaturation}>
                <XAxis dataKey="name" tick={{ fontSize: 8 }} interval={0} angle={-18} textAnchor="end" height={48} />
                <YAxis allowDecimals={false} tick={{ fontSize: 9 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#a78bfa" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="ox-empty">—</p>
          )
        )}
      </div>

      {chart(
        "Mean relevance by publication year",
        relevanceByYear.length > 1 ? (
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={relevanceByYear}>
              <XAxis dataKey="year" tick={{ fontSize: 10 }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 10 }} />
              <Tooltip />
              <Area type="monotone" dataKey="avg" stroke="#6366f1" fill="url(#oxGrad)" strokeWidth={2} />
              <defs>
                <linearGradient id="oxGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <p className="ox-empty">Trend requires multiple publication years.</p>
        ),
        true
      )}
    </div>
  );
}
