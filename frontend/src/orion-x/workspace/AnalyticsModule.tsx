
import { Card } from "../ui/Card";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import type { MetricCard } from "../../utils/researchMetrics";

type Stage = { id: string; label: string; seconds?: number };

type Props = { metrics: MetricCard[]; stages: Stage[] };

export function AnalyticsModule({ metrics, stages }: Props) {
  const chartData = stages.filter((s) => s.seconds != null).map((s) => ({
    name: s.label.length > 12 ? s.label.slice(0, 12) + "…" : s.label,
    seconds: s.seconds ?? 0,
  }));
  const maxSec = Math.max(...chartData.map((d) => d.seconds), 1);

  return (
    <Card title="Research analytics" className="ox-span-12" compact>
      {metrics.length > 0 && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 12 }}>
          {metrics.slice(0, 6).map((m) => (
            <div key={m.label} style={{ padding: 8, borderRadius: 8, border: "1px solid var(--ox-border)", background: "var(--ox-bg-subtle)" }}>
              <div style={{ fontSize: 16, fontWeight: 700 }}>{m.value}</div>
              <div style={{ fontSize: 9, color: "var(--ox-text-muted)", textTransform: "uppercase", marginTop: 2 }}>{m.label}</div>
            </div>
          ))}
        </div>
      )}
      {chartData.length > 0 ? (
        <>
          <div className="ox-chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
                <XAxis dataKey="name" tick={{ fontSize: 9, fill: "var(--ox-text-muted)" }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 9, fill: "var(--ox-text-muted)" }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: "var(--ox-surface-raised)", border: "1px solid var(--ox-border)", fontSize: 11 }} />
                <Bar dataKey="seconds" fill="var(--ox-accent)" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="ox-stage-bars" style={{ marginTop: 12 }}>
            {chartData.map((s) => (
              <div key={s.name} className="ox-stage-bar-row">
                <span>{s.name}</span>
                <div className="ox-stage-bar-track">
                  <div className="ox-stage-bar-fill" style={{ width: `${(s.seconds / maxSec) * 100}%` }} />
                </div>
                <span>{s.seconds.toFixed(1)}s</span>
              </div>
            ))}
          </div>
        </>
      ) : (
        <p className="ox-empty">Stage timing appears after pipeline completion.</p>
      )}
    </Card>
  );
}
