import { useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { ActivityEvent } from "../../hooks/useWorkflowActivity";
import type { ResearchVersion } from "../../hooks/useResearchVersions";
import type { GovernanceMetric } from "../../utils/ontologyGovernance";
import { governanceMissionStatement } from "../../utils/ontologyGovernance";
import { downloadFullReport, downloadFullReportJson } from "../../utils/reportExport";
import { sanitizeInternalSignal } from "../../utils/sanitizeReport";

const TABS = ["Governance", "Versions", "Activity", "Sources", "Risks"] as const;

type Props = {
  expanded: boolean;
  onToggleExpand: () => void;
  result: OrionResult | null;
  loading: boolean;
  workflowId: string | null;
  routedAgents: string[];
  events: ActivityEvent[];
  successMsg: string | null;
  topic: string;
  refs: import("../../types/orion").LiteratureRef[];
  versions: ResearchVersion[];
  activeVersionId: string | null;
  onSelectVersion: (versionId: string) => void;
  governance: GovernanceMetric[];
};

export function InsightRail({
  expanded,
  onToggleExpand,
  result,
  loading,
  workflowId,
  routedAgents,
  events,
  successMsg,
  topic,
  refs,
  versions,
  activeVersionId,
  onSelectVersion,
  governance,
}: Props) {
  const [tab, setTab] = useState<(typeof TABS)[number]>("Governance");
  const hasRiskSignals = Boolean(result?.hallucination_report || result?.integrity_report);
  const summary =
    sanitizeInternalSignal(result?.executive_summary || "") ||
    (typeof result?.formatted_report === "string"
      ? sanitizeInternalSignal(result.formatted_report)?.slice(0, 400)
      : null);

  if (!expanded) {
    return (
      <aside className="ox-rail ox-rail-collapsed" aria-label="Insight panel">
        <button
          type="button"
          className="ox-rail-expand-btn"
          onClick={onToggleExpand}
          aria-label="Expand insight panel"
          title="Expand insights"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden>
            <path d="M15 18l-6-6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
        </button>
      </aside>
    );
  }

  return (
    <aside className="ox-rail ox-rail-expanded" aria-label="Insight panel">
      <header className="ox-rail-header">
        <div>
          <strong>Intelligence rail</strong>
          <span className="ox-rail-sub">{governanceMissionStatement()}</span>
        </div>
        <button
          type="button"
          className="ox-rail-collapse-btn"
          onClick={onToggleExpand}
          aria-label="Collapse insight panel"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden>
            <path d="M9 18l6-6-6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
        </button>
      </header>

      <nav className="ox-rail-tabs">
        {TABS.map((t) => (
          <button
            key={t}
            type="button"
            className={`ox-rail-tab ${tab === t ? "active" : ""}`}
            onClick={() => setTab(t)}
          >
            {t}
          </button>
        ))}
      </nav>

      <div className="ox-rail-scroll">
        {tab === "Governance" && (
          <>
            {successMsg && (
              <div className="ox-insight-card ox-insight-success">
                <h4>Pipeline status</h4>
                <p>{successMsg}</p>
              </div>
            )}
            <div className="ox-insight-card">
              <h4>Ontology routing stabilization</h4>
              <p className="ox-insight-lead">
                {loading
                  ? "Two-stage domain router active — hard ontology stabilization in progress."
                  : summary || "Launch research to activate validator-first governance."}
              </p>
            </div>
            <div className="ox-governance-grid">
              {governance.length === 0 ? (
                <p className="ox-empty-hint">Governance metrics populate after pipeline completion.</p>
              ) : (
                governance.map((m) => (
                  <div key={m.id} className={`ox-governance-metric ${m.status}`}>
                    <span className="label">{m.label}</span>
                    <span className="value">{m.value}</span>
                    <span className="target">{m.target}</span>
                  </div>
                ))
              )}
            </div>
            {workflowId && (
              <div className="ox-insight-card">
                <h4>Workflow</h4>
                <p className="ox-mono">{workflowId}</p>
              </div>
            )}
            {routedAgents.length > 0 && (
              <div className="ox-insight-card">
                <h4>Routed agents</h4>
                <ul className="ox-rail-list">
                  {routedAgents.map((a) => (
                    <li key={a}>{a}</li>
                  ))}
                </ul>
              </div>
            )}
            <div className="ox-insight-card">
              <h4>Export</h4>
              <div className="ox-rail-actions">
                <button
                  type="button"
                  className="ox-chip ox-chip-accent"
                  disabled={!result}
                  onClick={() => result && downloadFullReport(result, topic, refs)}
                >
                  Report (.md)
                </button>
                <button
                  type="button"
                  className="ox-chip"
                  disabled={!result}
                  onClick={() => result && downloadFullReportJson(result, topic)}
                >
                  JSON
                </button>
              </div>
            </div>
          </>
        )}

        {tab === "Versions" && (
          <>
            {versions.length === 0 ? (
              <p className="ox-empty-hint">
                Each completed run creates a version. Re-run the same session to compare evolution.
              </p>
            ) : (
              versions.map((v) => (
                <button
                  key={v.id}
                  type="button"
                  className={`ox-version-row ${activeVersionId === v.id ? "active" : ""}`}
                  onClick={() => onSelectVersion(v.id)}
                >
                  <span className="ox-version-label">{v.label}</span>
                  <span className="ox-version-time">
                    {new Date(v.createdAt).toLocaleString(undefined, {
                      month: "short",
                      day: "numeric",
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </span>
                  <span className="ox-version-topic">{v.topic.slice(0, 48)}</span>
                </button>
              ))
            )}
          </>
        )}

        {tab === "Activity" && (
          <div className="ox-timeline">
            {events.length === 0 ? (
              <p className="ox-empty">Activity streams when a workflow is running.</p>
            ) : (
              events.map((e) => (
                <div key={e.id} className="ox-timeline-item">
                  <strong>{e.time}</strong>
                  {e.message}
                </div>
              ))
            )}
          </div>
        )}

        {tab === "Sources" && (
          <div className="ox-insight-card">
            <h4>Verified literature</h4>
            <ul className="ox-rail-list">
              {(result?.ranked_references ?? refs).slice(0, 12).map((r, i) => (
                <li key={i}>
                  {r.title || "Untitled"}
                  {r.year ? ` (${r.year})` : ""}
                </li>
              ))}
            </ul>
            {!result && refs.length === 0 && <p className="ox-empty">No sources indexed.</p>}
          </div>
        )}

        {tab === "Risks" && (
          <>
            {!hasRiskSignals && <p className="ox-empty-hint">No active risk signals.</p>}
            {result?.hallucination_report && (
              <div className="ox-insight-card ox-insight-warn">
                <h4>Evidence quality note</h4>
                <p>{sanitizeInternalSignal(String(result.hallucination_report)).slice(0, 500)}</p>
              </div>
            )}
            {result?.integrity_report && (
              <div className="ox-insight-card ox-insight-warn">
                <h4>Integrity note</h4>
                <p>{sanitizeInternalSignal(String(result.integrity_report)).slice(0, 500)}</p>
              </div>
            )}
          </>
        )}
      </div>
    </aside>
  );
}
