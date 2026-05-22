import { GALAXY_YEAR_MAX, GALAXY_YEAR_MIN } from "../../utils/literatureGalaxyLayout";

type Props = {
  yearMin: number;
  yearMax: number;
  onChange: (span: { min: number; max: number }) => void;
};

export function LiteratureYearSpanBar({ yearMin, yearMax, onChange }: Props) {
  const lo = Math.min(yearMin, yearMax);
  const hi = Math.max(yearMin, yearMax);

  return (
    <div className="ox-year-span-bar" role="group" aria-label="Literature publication years">
      <span className="ox-year-span-title">Literature years</span>
      <div className="ox-year-span-controls">
        <label className="ox-year-span-field">
          <span>From</span>
          <input
            type="number"
            min={GALAXY_YEAR_MIN}
            max={GALAXY_YEAR_MAX}
            value={lo}
            onChange={(e) => {
              const v = Math.min(GALAXY_YEAR_MAX, Math.max(GALAXY_YEAR_MIN, Number(e.target.value) || GALAXY_YEAR_MIN));
              onChange({ min: Math.min(v, hi), max: hi });
            }}
          />
        </label>
        <input
          type="range"
          className="ox-year-span-range"
          min={GALAXY_YEAR_MIN}
          max={hi}
          value={lo}
          onChange={(e) => {
            const v = Number(e.target.value);
            onChange({ min: Math.min(v, hi), max: hi });
          }}
          aria-label="Earliest year"
        />
        <span className="ox-year-span-dash">{lo}</span>
        <span className="ox-year-span-sep">—</span>
        <span className="ox-year-span-dash">{hi}</span>
        <input
          type="range"
          className="ox-year-span-range"
          min={lo}
          max={GALAXY_YEAR_MAX}
          value={hi}
          onChange={(e) => {
            const v = Number(e.target.value);
            onChange({ min: lo, max: Math.max(v, lo) });
          }}
          aria-label="Latest year"
        />
        <label className="ox-year-span-field">
          <span>To</span>
          <input
            type="number"
            min={GALAXY_YEAR_MIN}
            max={GALAXY_YEAR_MAX}
            value={hi}
            onChange={(e) => {
              const v = Math.min(GALAXY_YEAR_MAX, Math.max(GALAXY_YEAR_MIN, Number(e.target.value) || GALAXY_YEAR_MAX));
              onChange({ min: lo, max: Math.max(v, lo) });
            }}
          />
        </label>
      </div>
      <button
        type="button"
        className="ox-year-span-reset"
        onClick={() => onChange({ min: GALAXY_YEAR_MIN, max: GALAXY_YEAR_MAX })}
      >
        Full span
      </button>
    </div>
  );
}
