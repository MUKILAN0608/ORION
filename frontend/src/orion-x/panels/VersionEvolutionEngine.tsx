import { PanelShell } from "../components/PanelShell";

interface Props {
  lineageText: string | null;
  canCompare: boolean;
}

export function VersionEvolutionEngine({ lineageText, canCompare }: Props) {
  return (
    <PanelShell title="Version Evolution Engine" className="ox-col-6" defaultCollapsed>
      {lineageText ? (
        <pre className="ox-version-tree">{lineageText}</pre>
      ) : (
        <p className="ox-empty-hint">
          Semantic diffs and methodology evolution are recorded when multiple research versions exist.
        </p>
      )}
      {canCompare && (
        <div className="ox-output-actions" style={{ marginTop: "0.5rem" }}>
          <button type="button" className="ox-chip-btn" disabled>
            Compare versions
          </button>
          <button type="button" className="ox-chip-btn" disabled>
            Export lineage
          </button>
        </div>
      )}
    </PanelShell>
  );
}
