import type { LiteratureRef, OrionResult } from "../../types/orion";
import {
  buildEnterpriseReportMarkdown,
  downloadBlob,
  downloadFullReport,
  downloadFullReportJson,
  downloadFullReportPdf,
} from "../../utils/reportExport";

type Props = {
  result: OrionResult;
  topic: string;
  refs: LiteratureRef[];
};

function exportJsonArtifact(filename: string, payload: unknown) {
  downloadBlob(filename, JSON.stringify(payload, null, 2), "application/json;charset=utf-8");
}

export function ExportSection({ result, topic, refs }: Props) {
  const reportPreview =
    (typeof result.research_proposal_markdown === "string" && result.research_proposal_markdown.trim()) ||
    (typeof result.final_report === "string" && result.final_report.trim()) ||
    "";

  return (
    <section className="ox-export-section" id="ox-export-panel">
      <div className="ox-export-hero">
        <div>
          <p className="ox-page-eyebrow">Publication exports</p>
          <h2>Export deliverables</h2>
          <p>PDF, structured contracts, methodology blueprint, and literature graph artifacts.</p>
        </div>
        <div className="ox-export-actions">
          <button type="button" className="ox-btn-primary" onClick={() => downloadFullReportPdf(result, topic, refs)}>
            Download PDF
          </button>
          <button type="button" className="ox-btn" onClick={() => downloadFullReport(result, topic, refs)}>
            Markdown report
          </button>
        </div>
      </div>

      <div className="ox-export-grid">
        <article className="ox-export-card">
          <h3>Research summary</h3>
          <p>Full enterprise report for sharing, review, and archival.</p>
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
              Summary Markdown
            </button>
            <button type="button" className="ox-btn" onClick={() => downloadFullReportJson(result, topic)}>
              Full JSON
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Methodology blueprint</h3>
          <p>Architecture contract powering the interactive methodology workspace.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() => exportJsonArtifact(`orion-methodology-${Date.now()}.json`, result.methodology_blueprint || {})}
            >
              Export methodology
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Literature graph</h3>
          <p>Nodes and edges for the interactive intelligence map and citation propagation.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() => exportJsonArtifact(`orion-literature-graph-${Date.now()}.json`, result.literature_graph || {})}
            >
              Export graph JSON
            </button>
          </div>
        </article>

        <article className="ox-export-card">
          <h3>Benchmark governance</h3>
          <p>Mandatory baselines, benchmark risks, and evaluation contracts from the run.</p>
          <div className="ox-export-card-actions">
            <button
              type="button"
              className="ox-btn"
              onClick={() =>
                exportJsonArtifact(`orion-benchmarks-${Date.now()}.json`, result.benchmark_intelligence || {})
              }
            >
              Export benchmarks
            </button>
          </div>
        </article>
      </div>

      <div className="ox-export-preview">
        <div className="ox-export-preview-head">
          <h3>Publication preview</h3>
          <span>{topic || result.mission || "Research mission"}</span>
        </div>
        <pre className="ox-export-preview-body">{reportPreview.slice(0, 6000) || "Preview will appear after a run."}</pre>
      </div>
    </section>
  );
}
