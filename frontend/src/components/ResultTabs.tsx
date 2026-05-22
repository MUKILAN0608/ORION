import { useState } from "react";
import type { OrionResult, TabId } from "../types/orion";
import { refsToTableRows, getMergedReferences } from "../utils/refs";
import { literatureTrendData, splitH2Sections } from "../utils/markdown";
import { RefsTable } from "./RefsTable";
import { JsonBlock } from "./JsonBlock";
import { PreBlock } from "./PreBlock";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

const TABS: { id: TabId; label: string }[] = [
  { id: "executive", label: "Executive summary & mission" },
  { id: "literature", label: "Literature" },
  { id: "synthesis", label: "Synthesis & governor report" },
  { id: "runtime", label: "Runtime" },
  { id: "benchmarks", label: "Benchmarks" },
  { id: "diagnostics", label: "Explainability & diagnostics" },
  { id: "agents", label: "Agents & council" },
  { id: "publication", label: "Publication" },
  { id: "constraints", label: "Constraints profile" },
  { id: "recency", label: "Recency policy & raw fields" },
];

interface Props {
  result: OrionResult;
}

export function ResultTabs({ result }: Props) {
  const [tab, setTab] = useState<TabId>("executive");
  const refs = getMergedReferences(result);
  const rows = refsToTableRows(refs);
  const litIntel = (result.literature_intelligence || {}) as Record<string, unknown>;
  const recency = (result.literature_recency_policy || {}) as Record<string, unknown>;
  const bench = result.benchmark_intelligence || {};
  const stages = result.profiling?.stage_seconds || {};
  const stageRows = Object.entries(stages).map(([k, v]) => ({ component: k, seconds: v }));
  const trend = literatureTrendData(litIntel);
  const formatted = (result.structured_synthesis || result.formatted_report || "").trim();
  const sections = splitH2Sections(formatted);
  const [sectionIdx, setSectionIdx] = useState(0);

  return (
    <>
      <nav className="tabs">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            className={`tab-btn ${tab === t.id ? "active" : ""}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </nav>

      <div className="tab-panel">
        {tab === "executive" && (
          <>
            <div className="markdown-body">{result.executive_summary || "_No executive summary._"}</div>
            <h3>Mission</h3>
            <PreBlock text={result.mission || ""} maxHeight={200} />
            <h3>Goals</h3>
            <PreBlock text={String(result.goals ?? "")} maxHeight={120} />
            <h3>Routed agents</h3>
            <ul className="tag-list">{(result.routed_domain_agents || []).map((a) => <li key={a}>{a}</li>)}</ul>
            <h3>Selected domains</h3>
            <ul className="tag-list">{(result.selected_domains || []).map((d) => <li key={d}>{d}</li>)}</ul>
          </>
        )}

        {tab === "literature" && (
          <>
            <p className="caption" style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
              Recency policy: min year ≥ {String(recency.min_publication_year ?? "—")} (window{" "}
              {String(recency.year_window ?? "—")} years).
            </p>
            <RefsTable rows={rows} />
            {trend.length > 0 && (
              <>
                <h3>Publications by year (from ranked metadata)</h3>
                <div className="chart-wrap">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={trend}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2a3544" />
                      <XAxis dataKey="year" stroke="#8b9aaf" />
                      <YAxis stroke="#8b9aaf" />
                      <Tooltip />
                      <Bar dataKey="count" fill="#3d8bfd" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </>
            )}
            <h3>Literature intelligence (JSON)</h3>
            <JsonBlock data={litIntel} />
          </>
        )}

        {tab === "synthesis" && (
          <>
            <h3>Research proposal (ORION schema)</h3>
            <PreBlock text={result.research_proposal_markdown || ""} maxHeight={520} />
            <h3>Structured synthesis (dynamic)</h3>
            <PreBlock text={formatted} maxHeight={520} />
            <h3>Governor / primary report</h3>
            <PreBlock text={(result.final_report || "").slice(0, 50000)} maxHeight={520} />
            {sections.length > 1 && (
              <>
                <h3>Browse structured sections (H2)</h3>
                <div className="section-picker field">
                  <select
                    value={sectionIdx}
                    onChange={(e) => setSectionIdx(Number(e.target.value))}
                  >
                    {sections.map((s, i) => (
                      <option key={s.title} value={i}>{s.title}</option>
                    ))}
                  </select>
                </div>
                <PreBlock text={sections[sectionIdx]?.body.slice(0, 30000) || ""} />
              </>
            )}
          </>
        )}

        {tab === "runtime" && (
          <>
            <div className="data-table-wrap">
              <table className="data-table">
                <thead><tr><th>Component</th><th>Seconds</th></tr></thead>
                <tbody>
                  {stageRows.map((r) => (
                    <tr key={r.component}><td>{r.component}</td><td>{r.seconds}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            {stageRows.length > 0 && (
              <div className="chart-wrap">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stageRows} layout="vertical" margin={{ left: 80 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#2a3544" />
                    <XAxis type="number" stroke="#8b9aaf" />
                    <YAxis type="category" dataKey="component" width={120} stroke="#8b9aaf" />
                    <Tooltip />
                    <Bar dataKey="seconds" fill="#6366f1" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
            <JsonBlock
              data={{
                memory_mb: result.profiling?.memory_mb,
                cpu_percent: result.profiling?.cpu_percent,
                api_latency: result.profiling?.api_latency_seconds,
              }}
            />
          </>
        )}

        {tab === "benchmarks" && (
          <>
            <h3>Mandatory baselines (from run)</h3>
            <ul className="tag-list">{(bench.mandatory_baselines || []).map((b) => <li key={b}>{b}</li>)}</ul>
            <h3>Benchmark risks (from run)</h3>
            <ul className="tag-list">{(bench.benchmark_risks || []).map((b) => <li key={b}>{b}</li>)}</ul>
          </>
        )}

        {tab === "diagnostics" && (
          <>
            <h3>Semantic consistency</h3>
            <PreBlock text={result.semantic_consistency_signal || ""} />
            <h3>Explainability trace</h3>
            <PreBlock text={result.explainability_trace || ""} />
            <h3>Failure diagnostics</h3>
            <PreBlock text={result.failure_diagnostics || ""} />
          </>
        )}

        {tab === "agents" && (
          <>
            <h3>Scientific council</h3>
            <PreBlock text={result.scientific_council || ""} />
            <h3>Integrity</h3>
            <PreBlock text={result.integrity_report || ""} />
            <h3>Hallucination prevention</h3>
            <PreBlock text={result.hallucination_report || ""} />
          </>
        )}

        {tab === "publication" && (
          <>
            <div className="markdown-body">{result.publication_readiness || "_No publication readiness text._"}</div>
            <h3>Venue / index recommendations</h3>
            <div className="markdown-body">{result.scopus_recommendations || "_None._"}</div>
            <h3>Impact estimate</h3>
            <div className="markdown-body">{result.impact_estimate || "_None._"}</div>
            <h3>Novelty validation (text)</h3>
            <PreBlock text={result.novelty_validation || ""} />
          </>
        )}

        {tab === "constraints" && <JsonBlock data={result.combined_constraints_profile} />}

        {tab === "recency" && (
          <>
            <JsonBlock data={recency} />
            <h3>Full literature_intelligence</h3>
            <JsonBlock data={litIntel} />
          </>
        )}
      </div>
    </>
  );
}
