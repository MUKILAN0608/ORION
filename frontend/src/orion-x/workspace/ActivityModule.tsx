import { Card } from "../ui/Card";
import type { ActivityEvent } from "../../hooks/useWorkflowActivity";
import type { OrionResult } from "../../types/orion";
import type { MetricCard } from "../../utils/researchMetrics";

type Props = {
  events: ActivityEvent[];
  loading: boolean;
  result: OrionResult | null;
  workflowId: string | null;
  apiOk: boolean | null;
  error: string | null;
  metrics: MetricCard[];
};

export function ActivityModule({
  events,
  loading,
  result,
  workflowId,
  apiOk,
  error,
  metrics,
}: Props) {
  const lines: string[] = [];
  if (error) lines.push(`[error] ${error}`);
  if (apiOk === false) lines.push("[system] Connection to research cloud unavailable.");
  if (apiOk === true) lines.push("[system] Research cloud connected.");
  if (workflowId) lines.push(`[workflow] ${workflowId}`);
  if (result?.routed_domain_agents?.length) {
    lines.push(`[specialists] ${result.routed_domain_agents.join(", ")}`);
  }
  if (result?.research_pipeline_warnings?.length) {
    for (const w of result.research_pipeline_warnings) {
      lines.push(`[warning] ${w}`);
    }
  }
  if (result?.failure_diagnostics) {
    lines.push(`[diagnostics] ${String(result.failure_diagnostics).slice(0, 500)}`);
  }
  for (const m of metrics) {
    if (m.variant === "warn" || m.variant === "danger") {
      lines.push(`[metric] ${m.label}: ${m.value}`);
    }
  }
  if (lines.length === 0 && !loading) {
    lines.push("[system] No diagnostic entries for this session.");
  }
  if (loading) lines.unshift("[system] Pipeline executing…");

  return (
    <Card title="Diagnostics" className="ox-span-12" compact>
      <p className="ox-logs-intro">
        Technical routing, specialists, and diagnostics appear here — kept off the main workspace.
      </p>
      <div className="ox-logs-block">
        <h4>Event stream</h4>
        <div className="ox-feed ox-feed-logs">
          {events.length === 0 ? (
            <p className="ox-empty">No live events. Events appear when distributed workflow is active.</p>
          ) : (
            events.map((e) => (
              <div key={e.id} className="ox-feed-item">
                <span className="ox-feed-time">{e.time}</span>
                <span className="ox-feed-msg">{e.message}</span>
              </div>
            ))
          )}
        </div>
      </div>
      <div className="ox-logs-block">
        <h4>Diagnostics</h4>
        <pre className="ox-logs-pre">
          {lines.join("\n")}
        </pre>
      </div>
    </Card>
  );
}
