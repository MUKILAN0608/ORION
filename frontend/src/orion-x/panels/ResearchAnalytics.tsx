import { PanelShell } from "../components/PanelShell";
import type { MetricCard } from "../../utils/researchMetrics";

interface Props { metrics: MetricCard[]; }

export function ResearchAnalytics({ metrics }: Props) {
  return (
    <PanelShell title="Research Analytics" className="ox-col-4">
      {metrics.length === 0 ? (
        <p className="ox-empty-hint">Metrics appear after a completed research run.</p>
      ) : (
        <div className="ox-metric-grid" style={{ gridTemplateColumns: "repeat(2, 1fr)" }}>
          {metrics.map((m) => (
            <div key={m.label} className={`ox-metric-card ${m.variant ?? ""}`}>
              <div className="value">{m.value}</div>
              <div className="label">{m.label}</div>
            </div>
          ))}
        </div>
      )}
    </PanelShell>
  );
}
