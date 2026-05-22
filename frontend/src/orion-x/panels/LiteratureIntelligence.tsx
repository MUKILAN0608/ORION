import { PanelShell } from "../components/PanelShell";
import type { LiteratureRef } from "../../types/orion";

interface Props {
  refs: LiteratureRef[];
  loading: boolean;
  litNotes: string[];
}

export function LiteratureIntelligence({ refs, loading, litNotes }: Props) {
  const papers = refs.slice(0, 12);
  return (
    <PanelShell title="Literature Intelligence" className="ox-col-6">
      <div className="ox-paper-list">
        {papers.length === 0 && !loading && (
          <p className="ox-empty-hint">Run research to populate literature intelligence.</p>
        )}
        {loading && papers.length === 0 && (
          <p className="ox-empty-hint ox-loading-text">Retrieving literature from configured providers.</p>
        )}
        {papers.map((p, i) => (
          <div key={i} className="ox-paper-item">
            <div className="title">{p.title || "Untitled"}</div>
            <div className="meta">
              {[p.year, p.citations != null ? `citations ${p.citations}` : null, p.methodology]
                .filter(Boolean)
                .join(" · ")}
            </div>
          </div>
        ))}
      </div>
      {litNotes.length > 0 && (
        <ul className="ox-lit-notes">
          {litNotes.map((n, i) => (
            <li key={i}>{n}</li>
          ))}
        </ul>
      )}
    </PanelShell>
  );
}
