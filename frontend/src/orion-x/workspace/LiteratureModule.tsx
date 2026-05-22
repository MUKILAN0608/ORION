import { useMemo } from "react";
import { Card } from "../ui/Card";
import type { LiteratureRef } from "../../types/orion";
import { refsToTableRows } from "../../utils/refs";
import { parseYear } from "../../utils/literatureGalaxyLayout";

type Props = { refs: LiteratureRef[]; loading: boolean; yearMin: number; yearMax: number };

export function LiteratureModule({ refs, loading, yearMin, yearMax }: Props) {
  const lo = Math.min(yearMin, yearMax);
  const hi = Math.max(yearMin, yearMax);
  const filtered = useMemo(
    () => refs.filter((r) => {
      const y = parseYear(r);
      return y >= lo && y <= hi;
    }),
    [refs, lo, hi]
  );
  const rows = refsToTableRows(filtered);

  return (
    <Card title="Reference corpus" className="ox-span-12" compact>
      {rows.length === 0 ? (
        <p className="ox-empty">
          {loading
            ? "Retrieving literature…"
            : "No papers in this year range. Widen the span above or run research."}
        </p>
      ) : (
        <div className="ox-lit-table-wrap ox-lit-table-panel">
          <table className="ox-lit-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Year</th>
                <th>Citations</th>
                <th>Relevance</th>
                <th>Domain</th>
                <th>Methodology</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, i) => (
                <tr key={i}>
                  <td className="ox-lit-title">
                    {r.url ? (
                      <a href={r.url} target="_blank" rel="noopener noreferrer">
                        {r.title}
                      </a>
                    ) : (
                      r.title
                    )}
                  </td>
                  <td>{r.year}</td>
                  <td>{r.citations}</td>
                  <td>
                    <span className="ox-lit-score">{r.relevanceScore.toFixed(2)}</span>
                  </td>
                  <td>{r.domainAlignment}</td>
                  <td className="ox-lit-method">{r.methodology || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="ox-lit-count">
            {rows.length} references in {lo}–{hi}
            {filtered.length < refs.length ? ` (${refs.length} total)` : ""}
          </p>
        </div>
      )}
    </Card>
  );
}
