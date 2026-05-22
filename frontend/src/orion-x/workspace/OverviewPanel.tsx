import type { LiteratureRef, OrionResult } from "../../types/orion";
import { KpiStrip } from "./KpiStrip";
import type { MetricCard } from "../../utils/researchMetrics";
import { Card } from "../ui/Card";
import { downloadFullReport, downloadFullReportJson, downloadFullReportPdf } from "../../utils/reportExport";

type Props = {
  result: OrionResult | null;
  metrics: MetricCard[];
  refCount: number;
  apiOk: boolean | null;
  successMsg: string | null;
  hasPastResult: boolean;
  topic: string;
  refs: LiteratureRef[];
  loading: boolean;
};

export function OverviewPanel({
  result,
  metrics,
  refCount,
  apiOk,
  successMsg,
  hasPastResult,
  topic,
  refs,
  loading,
}: Props) {
  const summary =
    result?.executive_summary ||
    (typeof result?.formatted_report === "string"
      ? result.formatted_report.slice(0, 600)
      : null);

  return (
    <>
      <section className="ox-mission-banner ox-mission-banner-soft">
        <div>
          <h2>Scientific intelligence workspace</h2>
          <p>
            Autonomous literature synthesis and discovery — explore the corpus, methodology, and full outputs from
            the workspace navigation.
          </p>
        </div>
      </section>

      {successMsg && <div className="ox-alert ox-alert-success">{successMsg}</div>}

      <KpiStrip metrics={metrics} refCount={refCount} loading={loading} apiOk={apiOk} />

      {hasPastResult && result ? (
        <Card
          title="Executive synthesis"
          className="ox-span-12"
          compact
          action={
            <div className="ox-inline-actions">
              <button
                type="button"
                className="ox-btn ox-btn-sm ox-btn-primary"
                onClick={() => result && downloadFullReportPdf(result, topic, refs)}
              >
                PDF
              </button>
              <button
                type="button"
                className="ox-btn ox-btn-sm"
                onClick={() => downloadFullReport(result, topic, refs)}
              >
                Markdown
              </button>
              <button
                type="button"
                className="ox-btn ox-btn-sm"
                onClick={() => downloadFullReportJson(result, topic)}
              >
                JSON
              </button>
            </div>
          }
        >
          <p className="ox-result-summary">
            {summary ||
              "Synthesis complete. Open Literature for the interactive corpus, Methodology for the proposed approach, and Outputs for the full document."}
          </p>
          {refCount > 0 && (
            <div className="ox-result-meta">
              <span>{refCount} sources linked to this synthesis</span>
            </div>
          )}
        </Card>
      ) : (
        !loading && (
          <Card title="Welcome" className="ox-span-12" compact>
            <p className="ox-empty-hint">
              Describe your research mission in the composer below. Past runs stay in the sidebar for
              quick return.
            </p>
          </Card>
        )
      )}
    </>
  );
}
