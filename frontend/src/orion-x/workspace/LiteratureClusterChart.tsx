import { useMemo } from "react";
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { LiteratureRef } from "../../types/orion";
import { parseYear } from "../../utils/literatureGalaxyLayout";

const PALETTE = [
  "#6366f1",
  "#22d3ee",
  "#34d399",
  "#fbbf24",
  "#f472b6",
  "#a78bfa",
  "#fb923c",
  "#94a3b8",
];

type Props = {
  refs: LiteratureRef[];
  yearMin: number;
  yearMax: number;
};

export function LiteratureClusterChart({ refs, yearMin, yearMax }: Props) {
  const data = useMemo(() => {
    const lo = Math.min(yearMin, yearMax);
    const hi = Math.max(yearMin, yearMax);
    const counts = new Map<string, number>();
    for (const r of refs) {
      const y = parseYear(r);
      if (y < lo || y > hi) continue;
      const raw = (r.methodology_family || r.methodology || "General").trim() || "General";
      const name = raw.length > 36 ? `${raw.slice(0, 34)}…` : raw;
      counts.set(name, (counts.get(name) ?? 0) + 1);
    }
    return Array.from(counts.entries())
      .map(([name, count]) => ({ name, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 14);
  }, [refs, yearMin, yearMax]);

  if (!data.length) {
    return <p className="ox-empty">No papers in this year span for clustering.</p>;
  }

  return (
    <div className="ox-lit-cluster-chart">
      <p className="ox-lit-cluster-hint">
        Papers grouped by methodology family (from corpus metadata). Widen the year span to see more.
      </p>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart
          data={data}
          layout="vertical"
          margin={{ left: 4, right: 12, top: 4, bottom: 4 }}
        >
          <XAxis
            type="number"
            stroke="var(--ox-text-muted)"
            tick={{ fill: "var(--ox-text-muted)", fontSize: 10 }}
            allowDecimals={false}
          />
          <YAxis
            type="category"
            dataKey="name"
            width={118}
            tick={{ fill: "var(--ox-text-secondary)", fontSize: 10 }}
            interval={0}
          />
          <Tooltip
            cursor={{ fill: "var(--ox-accent-soft)" }}
            contentStyle={{
              background: "var(--ox-surface-raised)",
              border: "1px solid var(--ox-border)",
              borderRadius: 8,
              color: "var(--ox-text)",
              fontSize: 12,
            }}
            formatter={(value: number) => [`${value} papers`, "Count"]}
          />
          <Bar dataKey="count" name="Papers" radius={[0, 6, 6, 0]}>
            {data.map((_, i) => (
              <Cell key={`c-${i}`} fill={PALETTE[i % PALETTE.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
