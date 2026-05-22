type Stage = { id: string; label: string; seconds?: number };

type Props = {
  loading: boolean;
  workflowId: string | null;
  stages: Stage[];
};

export function StatusStrip({ loading, workflowId, stages }: Props) {
  const items =
    stages.length > 0
      ? stages.map((s) => ({
          id: s.id,
          label: s.label,
          detail: s.seconds != null ? `${s.seconds.toFixed(1)}s` : undefined,
          pct: s.seconds,
        }))
      : [{ id: "run", label: "Autonomous research", detail: workflowId?.slice(0, 8), pct: loading ? 50 : 0 }];

  const max = Math.max(...items.map((i) => i.pct ?? 0), 1);

  return (
    <footer className="ox-status-strip">
      {items.map((t) => (
        <div key={t.id} className={`ox-status-item ${loading ? "active" : ""}`}>
          {loading && <span className="indicator" />}
          <span>{t.label}</span>
          <span className="bar">
            <span style={{ width: `${((t.pct ?? 0) / max) * 100}%` }} />
          </span>
          {t.detail && <span className="ox-status-detail">{t.detail}</span>}
        </div>
      ))}
      <span className="ox-status-brand">ORION</span>
    </footer>
  );
}
