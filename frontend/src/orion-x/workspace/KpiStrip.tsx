import type { MetricCard } from "../../utils/researchMetrics";

type Props = {
  metrics: MetricCard[];
  refCount: number;
  loading: boolean;
  apiOk: boolean | null;
};

export function KpiStrip({ metrics, refCount, loading, apiOk }: Props) {
  const tiles: MetricCard[] = [
    {
      label: "Sources linked",
      value: String(refCount),
    },
  ];

  if (loading) {
    tiles.unshift({ label: "Discovery", value: "In progress" });
  } else if (apiOk === false) {
    tiles.unshift({ label: "Cloud", value: "Unavailable", variant: "danger" });
  } else if (apiOk === true) {
    tiles.unshift({ label: "Cloud", value: "Ready" });
  }

  const friendly = metrics.filter(
    (m) =>
      m.label.includes("saturation") ||
      m.label.includes("Publication") ||
      m.label.includes("duration") ||
      m.label.includes("Semantic")
  );
  for (const m of friendly.slice(0, 3)) {
    tiles.push({ label: m.label, value: m.value, variant: m.variant });
  }

  return (
    <div className="ox-kpi-strip">
      {tiles.map((m) => (
        <div
          key={`${m.label}-${m.value}`}
          className={`ox-kpi ${m.variant === "warn" ? "warn" : ""} ${m.variant === "danger" ? "danger" : ""}`}
        >
          <div className="ox-kpi-value">{m.value}</div>
          <div className="ox-kpi-label">{m.label}</div>
        </div>
      ))}
    </div>
  );
}
