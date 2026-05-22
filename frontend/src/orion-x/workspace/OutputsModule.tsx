import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import { downloadFullReport, downloadFullReportJson, downloadFullReportPdf } from "../../utils/reportExport";
import { ReportSectionView } from "./ReportSectionView";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

export function OutputsModule({ result, topic, refs }: Props) {
  const hasResult = Boolean(result);

  return (
    <div className="ox-outputs-wrap">
      <div className="ox-download-bar">
        <div>
          <h3 className="ox-download-title">Publication-grade research report</h3>
          <p className="ox-download-desc">
            Section-wise outputs with ontology-native synthesis, validation, and literature alignment.
            Mission integrity overrides all objectives.
          </p>
        </div>
        <div className="ox-download-actions">
          <button
            type="button"
            className="ox-btn-primary"
            disabled={!hasResult}
            onClick={() => result && downloadFullReportPdf(result, topic, refs)}
          >
            Download PDF
          </button>
          <button
            type="button"
            className="ox-btn"
            disabled={!hasResult}
            onClick={() => result && downloadFullReport(result, topic, refs)}
          >
            Markdown
          </button>
          <button
            type="button"
            className="ox-btn"
            disabled={!hasResult}
            onClick={() => result && downloadFullReportJson(result, topic)}
          >
            JSON
          </button>
        </div>
      </div>

      {!hasResult ? (
        <Card title="Research outputs" className="ox-span-12" compact>
          <p className="ox-empty-hint">
            Complete a research run or select a session under Past results to view section-wise reports.
          </p>
        </Card>
      ) : (
        <ReportSectionView result={result} topic={topic} refs={refs} />
      )}
    </div>
  );
}
