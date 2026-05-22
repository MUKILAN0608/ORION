import { useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import {
  REPORT_SECTIONS,
  downloadFullReport,
  downloadFullReportJson,
  exportSectionMarkdown,
  getSectionPreview,
  type ReportSectionKey,
} from "../../utils/reportExport";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

export function ReportSectionView({ result, topic, refs }: Props) {
  const available = REPORT_SECTIONS.filter((s) =>
    Boolean(getSectionPreview(result, s.key, 1))
  );
  const firstKey = available[0]?.key ?? REPORT_SECTIONS[0].key;
  const [activeKey, setActiveKey] = useState<ReportSectionKey>(firstKey);

  const active = REPORT_SECTIONS.find((s) => s.key === activeKey) ?? REPORT_SECTIONS[0];
  const fullText = getSectionPreview(result, active.key, 500_000);

  return (
    <div className="ox-report-sections">
      <nav className="ox-report-tabs" aria-label="Report sections">
        {REPORT_SECTIONS.map((s) => {
          const has = Boolean(getSectionPreview(result, s.key, 1));
          return (
            <button
              key={s.key}
              type="button"
              className={`ox-report-tab ${activeKey === s.key ? "active" : ""} ${has ? "" : "empty"}`}
              onClick={() => setActiveKey(s.key)}
            >
              {s.title}
            </button>
          );
        })}
      </nav>

      <article className="ox-report-panel">
        <header className="ox-report-panel-header">
          <div>
            <h3>{active.title}</h3>
            <p className="ox-report-panel-sub">{topic}</p>
          </div>
          <div className="ox-inline-actions">
            <button
              type="button"
              className="ox-btn ox-btn-sm"
              disabled={!fullText || !result}
              onClick={() => result && exportSectionMarkdown(result, active.key, topic)}
            >
              Export section
            </button>
            <button
              type="button"
              className="ox-btn ox-btn-sm"
              disabled={!result}
              onClick={() => result && downloadFullReport(result, topic, refs)}
            >
              Full report
            </button>
          </div>
        </header>
        <div className="ox-report-panel-body">
          {fullText ? (
            <pre className="ox-report-content">{fullText}</pre>
          ) : (
            <p className="ox-empty-hint">This section was not generated for the current research run.</p>
          )}
        </div>
      </article>
    </div>
  );
}
