import { useMemo } from "react";
import type { LiteratureRef, OrionResult } from "../../types/orion";
import { buildClusterLabelMap } from "../../utils/clusterLabels";
import { ResearchPaperMap } from "./ResearchPaperMap";

type Props = {
  refs: LiteratureRef[];
  loading: boolean;
  topic: string;
  yearMin: number;
  yearMax: number;
  result?: OrionResult | null;
};

export function LiteratureExplorer({ refs, loading, topic, yearMin, yearMax, result }: Props) {
  const labelMap = useMemo(() => buildClusterLabelMap(result ?? null), [result]);
  const landscape = result?.literature_landscape;
  const graphPapers = useMemo(() => {
    const nodes = result?.literature_graph?.nodes || [];
    return nodes.filter((node): node is Record<string, unknown> => Boolean(node && typeof node === "object" && node.type === "paper"));
  }, [result?.literature_graph?.nodes]);

  return (
    <div className="ox-literature-explorer ox-literature-polished">
      <ResearchPaperMap
        refs={refs}
        loading={loading}
        topic={topic}
        yearMin={yearMin}
        yearMax={yearMax}
        labelMap={labelMap}
        expanded
      />

      <section className="ox-paper-card-section">
        <div className="ox-paper-card-head">
          <div>
            <p className="ox-page-eyebrow">Existing research landscape</p>
            <h2>Literature intelligence review</h2>
          </div>
        </div>
        <div className="ox-landscape-grid">
          <article className="ox-landscape-card">
            <h3>Scientific trends</h3>
            <ul className="ox-frontpage-list">
              {(landscape?.scientific_trends || []).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="ox-landscape-card">
            <h3>Dominant methodologies</h3>
            <ul className="ox-frontpage-list">
              {(landscape?.dominant_methodologies || []).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="ox-landscape-card">
            <h3>Benchmark evolution</h3>
            <ul className="ox-frontpage-list">
              {(landscape?.benchmark_evolution || []).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="ox-landscape-card">
            <h3>Deployment ecosystems</h3>
            <ul className="ox-frontpage-list">
              {(landscape?.deployment_ecosystems || []).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="ox-landscape-card">
            <h3>Operational bottlenecks</h3>
            <ul className="ox-frontpage-list">
              {(landscape?.operational_bottlenecks || []).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="ox-landscape-card">
            <h3>Literature consensus</h3>
            <p className="ox-brief-prose">{landscape?.literature_consensus || "Consensus analysis will appear after literature indexing."}</p>
            {!!(landscape?.unresolved_challenges || []).length && (
              <ul className="ox-frontpage-list">
                {landscape?.unresolved_challenges?.map((item) => <li key={item}>{item}</li>)}
              </ul>
            )}
          </article>
        </div>
      </section>

      <section className="ox-paper-card-section">
        <div className="ox-paper-card-head">
          <div>
            <p className="ox-page-eyebrow">Evidence briefing</p>
            <h2>Research paper cards</h2>
          </div>
          <span>{loading ? "Refreshing literature..." : `${graphPapers.length || refs.length} paper cards`}</span>
        </div>
        <div className="ox-paper-card-grid">
          {(graphPapers.length ? graphPapers : refs).slice(0, 18).map((paper, index) => {
            const title = String(paper.title || "Untitled paper");
            const publisher = String((paper as { publisher?: unknown }).publisher || "Publisher pending");
            const url = String((paper as { url?: unknown }).url || "");
            const methodology = String((paper as { methodology?: unknown }).methodology || (paper as { methodology_family?: unknown }).methodology_family || "Methodology pending");
            const benchmark = String((paper as { benchmark_ecosystem?: unknown }).benchmark_ecosystem || (paper as { dominant_benchmark_family?: unknown }).dominant_benchmark_family || "Benchmark ecosystem pending");
            const novelty = String((paper as { novelty_contribution?: unknown }).novelty_contribution || (paper as { benchmark_importance?: unknown }).benchmark_importance || "Novelty contribution pending");
            const limitations = Array.isArray((paper as { limitations?: unknown }).limitations)
              ? ((paper as { limitations?: string[] }).limitations || [])
              : [];
            const deployment = String((paper as { deployment_realism?: unknown }).deployment_realism || "");
            const contribution = String((paper as { scientific_contribution?: unknown }).scientific_contribution || "");
            const relevance = Number((paper as { relevance_score?: unknown }).relevance_score || 0);

            return (
              <article key={`${title}-${index}`} className="ox-paper-card">
                <div className="ox-paper-card-top">
                  <span className="ox-paper-card-venue">{publisher}</span>
                  <span className="ox-paper-card-score">{Math.round(relevance * 100)}%</span>
                </div>
                <h3 className="ox-paper-card-title">
                  {url ? (
                    <a href={url} target="_blank" rel="noreferrer">
                      {title}
                    </a>
                  ) : (
                    title
                  )}
                </h3>
                <ul className="ox-paper-card-list">
                  <li>
                    <strong>Methodology:</strong> {methodology}
                  </li>
                  <li>
                    <strong>Novelty:</strong> {novelty}
                  </li>
                  <li>
                    <strong>Scientific Contribution:</strong> {contribution || "Scientific contribution pending"}
                  </li>
                  <li>
                    <strong>Benchmark:</strong> {benchmark}
                  </li>
                  <li>
                    <strong>Deployment:</strong> {deployment || "Deployment realism pending"}
                  </li>
                  <li>
                    <strong>Limitations:</strong> {limitations.length ? limitations.join(" ") : "Limitations pending"}
                  </li>
                </ul>
              </article>
            );
          })}
        </div>
      </section>
    </div>
  );
}
