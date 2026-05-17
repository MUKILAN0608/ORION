interface Props {
  refCount: number;
  totalSeconds: number | null;
  saturation: number | string | null;
  warningCount: number;
}

export function MetricsRow({ refCount, totalSeconds, saturation, warningCount }: Props) {
  return (
    <div className="metrics-row">
      <div className="metric-card">
        <div className="label">Retrieved references (this run)</div>
        <div className="value">{refCount}</div>
      </div>
      <div className="metric-card">
        <div className="label">Total runtime (s)</div>
        <div className="value">
          {totalSeconds != null ? totalSeconds.toFixed(2) : "—"}
        </div>
      </div>
      <div className="metric-card">
        <div className="label">Saturation estimate (literature intel)</div>
        <div className="value">{saturation ?? "—"}</div>
      </div>
      <div className="metric-card">
        <div className="label">Pipeline warnings</div>
        <div className="value">{warningCount}</div>
      </div>
    </div>
  );
}
