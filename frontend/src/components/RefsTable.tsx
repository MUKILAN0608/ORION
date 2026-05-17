import type { RefTableRow } from "../types/orion";

interface Props {
  rows: RefTableRow[];
}

export function RefsTable({ rows }: Props) {
  if (!rows.length) return <p className="empty-state">No reference rows.</p>;
  return (
    <div className="data-table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            <th>Title</th><th>Year</th><th>Citations</th><th>Relevance</th>
            <th>Methodology</th><th>Benchmark</th><th>Domain</th><th>URL</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <td>{r.title}</td>
              <td>{r.year}</td>
              <td>{r.citations}</td>
              <td>{r.relevanceScore.toFixed(3)}</td>
              <td>{r.methodology}</td>
              <td>{r.benchmarkImportance}</td>
              <td>{r.domainAlignment}</td>
              <td>{r.url ? <a href={r.url} target="_blank" rel="noreferrer">link</a> : "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
