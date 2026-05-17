interface Props {
  refCount: number;
  saturation: number;
  baselineCount: number;
}

export function ProgressBars({ refCount, saturation, baselineCount }: Props) {
  const refPct = Math.min(1, refCount / 40);
  const diversityPct = Math.min(1, Math.max(0, 1 - saturation));
  const baselinePct = Math.min(1, baselineCount / 8);

  return (
    <div className="progress-row">
      <div className="progress-item">
        <label>Reference volume (normalized to 40)</label>
        <div className="progress-bar"><span style={{ width: `${refPct * 100}%` }} /></div>
      </div>
      <div className="progress-item">
        <label>Diversity proxy (1 − saturation)</label>
        <div className="progress-bar"><span style={{ width: `${diversityPct * 100}%` }} /></div>
      </div>
      <div className="progress-item">
        <label>Baseline list length (normalized to 8)</label>
        <div className="progress-bar"><span style={{ width: `${baselinePct * 100}%` }} /></div>
      </div>
    </div>
  );
}
