import type { OrionResult } from "../../types/orion";
import { Card } from "../ui/Card";
import { buildResearchBrief } from "../../utils/researchBrief";

type Props = {
  result: OrionResult | null;
  hasPastResult: boolean;
  topic: string;
  loading: boolean;
  successMsg: string | null;
};

export function OverviewPanel({
  result,
  hasPastResult,
  topic,
  loading,
  successMsg,
}: Props) {
  const brief = buildResearchBrief(result, topic);

  if (!hasPastResult && !loading) {
    return (
      <div className="ox-research-brief-empty">
        <p>Define your mission below, use <strong>+</strong> to add constraints, then launch research.</p>
      </div>
    );
  }

  if (loading && !result) {
    return (
      <div className="ox-research-brief-loading">
        <span className="ox-spinner" aria-hidden />
        <span>Running autonomous research…</span>
      </div>
    );
  }

  return (
    <div className="ox-research-brief">
      {successMsg && <div className="ox-alert ox-alert-success ox-alert-compact">{successMsg}</div>}

      <Card title="Research topic" className="ox-brief-card" compact>
        <p className="ox-brief-lead">{brief.topic}</p>
      </Card>

      <div className="ox-brief-grid">
        <Card title="Problem statement" className="ox-brief-card" compact>
          <p className="ox-brief-body">
            {brief.problemStatement || "Problem framing will appear after the literature pass completes."}
          </p>
        </Card>
        <Card title="Research gap" className="ox-brief-card" compact>
          <p className="ox-brief-body">
            {brief.researchGap || "Gap synthesis will appear once the corpus is indexed."}
          </p>
        </Card>
      </div>

      {brief.noveltyNote && (
        <Card title="Novelty" className="ox-brief-card" compact>
          <p className="ox-brief-body">{brief.noveltyNote}</p>
        </Card>
      )}
    </div>
  );
}
