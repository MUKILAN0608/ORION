import { useEffect } from "react";
import { Card } from "../ui/Card";
import type { ActivityEvent } from "../../hooks/useWorkflowActivity";
import type { OrionResult } from "../../types/orion";
import type { MetricCard } from "../../utils/researchMetrics";
import { buildUserDiagnostics } from "../../utils/userDiagnostics";
import { useSessionResults } from "../../hooks/useSessionResults";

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
}: Props) {
  const { pruneStorage } = useSessionResults();

  useEffect(() => {
    pruneStorage();
  }, [pruneStorage]);

  const lines = buildUserDiagnostics(result, error, apiOk, loading);

  return (
    <Card title="Diagnostics" className="ox-span-12" compact>
      <p className="ox-logs-intro">
        User-facing status only — internal governance codes are summarized in plain language.
      </p>
      <div className="ox-logs-block">
        <h4>Status</h4>
        <ul className="ox-diag-list">
          {lines.map((line, i) => (
            <li key={i} className={`ox-diag-${line.level}`}>
              {line.message}
            </li>
          ))}
        </ul>
      </div>
      {workflowId && (
        <p className="ox-diag-workflow">
          Workflow: <code>{workflowId}</code>
        </p>
      )}
      <div className="ox-logs-block">
        <h4>Live events</h4>
        <div className="ox-feed ox-feed-logs">
          {events.length === 0 ? (
            <p className="ox-empty">Events appear when distributed workflow is active.</p>
          ) : (
            events.slice(-12).map((e) => (
              <div key={e.id} className="ox-feed-item">
                <span className="ox-feed-time">{e.time}</span>
                <span className="ox-feed-msg">{e.message}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </Card>
  );
}
