import { useMemo } from "react";
import { Card } from "../ui/Card";
import type { LiteratureRef } from "../../types/orion";
import { refsToTableRows } from "../../utils/refs";
import { parseYear } from "../../utils/literatureGalaxyLayout";

type Props = {
  refs: LiteratureRef[];
  loading: boolean;
  yearMin: number;
  yearMax: number;
  topic: string;
  labelMap?: Map<string, string>;
};

export function LiteratureModule({ refs, loading, yearMin, yearMax, topic, labelMap }: Props) {
  const lo = Math.min(yearMin, yearMax);
  const hi = Math.max(yearMin, yearMax);

  const rows = useMemo(() => {
    const filtered = refs
      .filter((r) => {
        const y = parseYear(r);
        return y >= lo && y <= hi;
      })
      .sort((a, b) => parseYear(a) - parseYear(b));
    return refsToTableRows(filtered, topic, labelMap);
  }, [refs, lo, hi, topic, labelMap]);

  return (
    <Card title="Literature corpus" className="ox-span-12 ox-lit-corpus-card" compact>
      {rows.length === 0 ? (
        <p className="ox-empty">
          {loading
            ? "Retrieving literature…"
            : "No papers in this year range. Adjust literature years on the Research page before launch."}
        </p>
      ) : (
        <div className="ox-lit-table-wrap ox-lit-table-panel ox-lit-table-full">
          <table className="ox-lit-table ox-lit-table-enterprise">
            <thead>
              <tr>
                <th className="ox-lit-col-num">#</th>
                <th>Year</th>
                <th>Title</th>
                <th>Paper topic</th>
                <th>Drawbacks & limitations</th>
                <th>Methodology cluster</th>
                <th>Alignment rationale</th>
                <th className="ox-lit-col-num">Relevance</th>
                <th className="ox-lit-col-num">Citations</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, i) => (
                <tr key={i}>
                  <td className="ox-lit-num">{i + 1}</td>
                  <td className="ox-lit-year">{r.year}</td>
                  <td className="ox-lit-title-full">
                    {r.url ? (
                      <a href={r.url} target="_blank" rel="noopener noreferrer" title={r.title}>
                        {r.title}
                      </a>
                    ) : (
                      <span title={r.title}>{r.title}</span>
                    )}
                  </td>
                  <td className="ox-lit-topic-cell">{r.paperTopic}</td>
                  <td className="ox-lit-drawback-cell">{r.drawback}</td>
                  <td className="ox-lit-cluster-cell">{r.cluster}</td>
                  <td className="ox-lit-connection-cell">{r.connection}</td>
                  <td className="ox-lit-num">
                    <span className="ox-lit-score">{r.relevanceScore.toFixed(2)}</span>
                  </td>
                  <td className="ox-lit-num">{r.citations}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="ox-lit-count">
            {rows.length} topic-aligned references · publication years {lo}–{hi}
          </p>
        </div>
      )}
    </Card>
  );
}
