import type { LiteratureRef, OrionResult } from "../../types/orion";
import {
  buildEnterpriseReportMarkdown,
  downloadBlob,
  downloadFullReport,
  downloadFullReportJson,
  downloadFullReportPdf,
} from "../../utils/reportExport";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

function exportJsonArtifact(filename: string, payload: unknown) {
  downloadBlob(filename, JSON.stringify(payload, null, 2), "application/json;charset=utf-8");
}

export function ExportPublicationPage({ result, topic, refs }: Props) {
  if (!result) {
    return (
      <div className="ox-export-page">
        <div className="ox-export-hero">
          <h2>Export & Publication</h2>
          <p>Run a research session to generate publication-ready deliverables.</p>
        </div>
      </div>
    );
  }

  const reportPreview =
    (typeof result.research_proposal_markdown === "string" && result.research_proposal_markdown.trim()) ||
    (typeof result.final_report === "string" && result.final_report.trim()) ||
    "";

  return (
    <div className="ox-export-page">
      <section className="ox-export-hero">
        <div>
          <p className="ox-page-eyebrow">Publication workspace</p>
          <h2>Export & Publication</h2>
          <p>
            Package the research report, structured contracts, and graph artifacts without leaving the
            workspace.
          </p>
        </div>
        <div className="ox-export-actions">
          <button type="button" className="ox-btn-primary" onClick={() => downloadFullReportPdf(result, topic, refs)}>
            Download PDF
          </button>
          <button type="button" className="ox-btn" onClick={() => downloadFullReport(result, topic, refs)}>
            Download Markdown
          </button>
        </div>
      </section>

      <section className="ox-export-grid">
        <article className="ox-export-card">
          <h3>Research summary</h3>
          <p>Export the full enterprise report as Markdown or JSON for sharing and archival.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() =>
                downloadBlob(
                  `orion-summary-${Date.now()}.md`,
                  buildEnterpriseReportMarkdown(result, topic, refs),
                  "text/markdown;charset=utf-8"
                )
              }
            >
              Download Research Summary
            </button>
            <button type="button" className="ox-btn" onClick={() => downloadFullReportJson(result, topic)}>
              Export Full JSON
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Methodology diagram</h3>
          <p>Export the topic-specific methodology blueprint contract used by the architecture page.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() => exportJsonArtifact(`orion-methodology-${Date.now()}.json`, result.methodology_blueprint || {})}
            >
              Export Methodology Diagram
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Literature graph</h3>
          <p>Export the graph-ready literature nodes and edges powering the interactive intelligence map.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() => exportJsonArtifact(`orion-literature-graph-${Date.now()}.json`, result.literature_graph || {})}
            >
              Export Literature Graph
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Dashboard metrics</h3>
          <p>Export the KPI, radar, and gap heatmap contract used by the analytics dashboard.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() => exportJsonArtifact(`orion-dashboard-${Date.now()}.json`, result.dashboard_contract || {})}
            >
              Export Dashboard
            </button>
          </div>
        </article>
      </section>

      <section className="ox-export-preview">
        <div className="ox-export-preview-head">
          <h3>Publication preview</h3>
          <span>{topic || result.mission || "Research mission"}</span>
        </div>
        <pre className="ox-export-preview-body">{reportPreview.slice(0, 6000) || "Preview will appear after a run."}</pre>
      </section>
    </div>
  );
}
