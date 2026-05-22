import { PanelShell } from "../components/PanelShell";
import type { OrionResult } from "../../types/orion";

const SECTIONS = [
  { key: "abstract", title: "Abstract", field: "executive_summary" },
  { key: "lit", title: "Literature Review", field: "structured_synthesis" },
  { key: "method", title: "Methodology", field: "research_proposal_markdown" },
  { key: "arch", title: "Architecture", field: "formatted_report" },
  { key: "exp", title: "Experiments", field: "benchmark_intelligence" },
  { key: "val", title: "Validation", field: "integrity_report" },
  { key: "future", title: "Future Work", field: "publication_readiness" },
];

interface Props { result: OrionResult | null; }

export function ResearchOutputs({ result }: Props) {
  return (
    <PanelShell title="Generated Research Outputs" className="ox-col-12">
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: "0.65rem" }}>
        {SECTIONS.map((s) => {
          const raw = result?.[s.field as keyof OrionResult];
          const text = typeof raw === "string" ? raw.slice(0, 220) : raw ? JSON.stringify(raw).slice(0, 180) : null;
          return (
            <div key={s.key} className="ox-output-card">
              <h4>{s.title}</h4>
              <p>{text || "Awaiting autonomous generation…"}</p>
              <div className="ox-output-actions">
                {["Refine", "Fork", "Validate", "Explain", "Export"].map((a) => (
                  <button key={a} type="button" className="ox-chip-btn">{a}</button>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </PanelShell>
  );
}
