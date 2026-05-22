import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import { downloadFullReportPdf } from "../../utils/reportExport";
import { ReportSectionView } from "./ReportSectionView";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

export function OutputsModule({ result, topic, refs }: Props) {
  const hasResult = Boolean(result);

  return (
    <div className="ox-outputs-wrap ox-outputs-enterprise">
      <div className="ox-download-bar">
        <div>
          <h3 className="ox-download-title">Research deliverables</h3>
          <p className="ox-download-desc">
            Full 11-section publication PDF (identity through scientific verdict). Constraints are
            excluded; governance sections 7–11 are shown in the tabs below.
          </p>
        </div>
        <div className="ox-download-actions">
          <button
            type="button"
            className="ox-btn-primary ox-btn-download-pdf"
            disabled={!hasResult}
            onClick={() => result && downloadFullReportPdf(result, topic, refs)}
          >
            Download PDF report
          </button>
        </div>
      </div>

      {!hasResult ? (
        <Card title="Research outputs" className="ox-span-12" compact>
          <p className="ox-empty-hint">
            Complete a research run or select a session under Past results to view structured outputs.
          </p>
        </Card>
      ) : (
        <ReportSectionView result={result} topic={topic} refs={refs} />
      )}
    </div>
  );
}
