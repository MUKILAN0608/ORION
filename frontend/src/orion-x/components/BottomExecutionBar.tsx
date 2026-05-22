interface Stage {
  id: string;
  label: string;
  seconds?: number;
}

interface Props {
  loading: boolean;
  workflowId: string | null;
  stages: Stage[];
}

export function BottomExecutionBar({ loading, workflowId, stages }: Props) {
  const items =
    stages.length > 0
      ? stages.map((s) => ({
          id: s.id,
          label: s.label,
          detail: s.seconds != null ? `${s.seconds.toFixed(1)}s` : undefined,
          active: loading,
        }))
      : [
          {
            id: "research",
            label: "Autonomous research",
            detail: workflowId ? workflowId.slice(0, 8) : undefined,
            active: loading,
          },
        ];

  return (
    <footer className="ox-bottom">
      {items.map((t) => (
        <div
          key={t.id}
          className={`ox-bottom-item ${t.active ? "" : "idle"}`}
        >
          <span className="indicator" />
          {t.label}
          {t.detail && <span className="ox-bottom-detail"> {t.detail}</span>}
        </div>
      ))}
    </footer>
  );
}
