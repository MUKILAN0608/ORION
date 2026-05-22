import type { OrionResult } from "../../types/orion";
import { buildResearchBrief } from "../../utils/researchBrief";
import { FormattedResearchText } from "./FormattedResearchText";

const LOGO = "/orion_logo.png";

type Props = {
  result: OrionResult | null;
  hasPastResult: boolean;
  topic: string;
  loading: boolean;
  successMsg: string | null;
  constraints: string[];
};

export function OverviewPanel({
  result,
  hasPastResult,
  topic,
  loading,
  successMsg,
  constraints,
}: Props) {
  const brief = buildResearchBrief(result, topic, constraints);

  if (!hasPastResult && !loading) {
    return (
      <div className="ox-home-hero">
        <img src={LOGO} alt="" className="ox-home-logo" width={88} height={88} />
        <h1 className="ox-home-title">ORION</h1>
        <p className="ox-home-tagline">Scientific intelligence cloud</p>
        <p className="ox-home-hint">
          Define your mission in the chat bar below. Use <strong>+</strong> for constraints — kept separate
          from the problem statement.
        </p>
      </div>
    );
  }

  if (loading && !result) {
    return (
      <div className="ox-home-hero ox-home-hero-loading">
        <img src={LOGO} alt="" className="ox-home-logo ox-home-logo-pulse" width={96} height={96} />
        <h1 className="ox-home-title">ORION</h1>
        <p className="ox-home-status">Running autonomous research…</p>
        <span className="ox-spinner ox-spinner-lg" aria-hidden />
      </div>
    );
  }

  return (
    <div className="ox-research-brief ox-research-brief-pro">
      {successMsg && <div className="ox-alert ox-alert-success ox-alert-compact">{successMsg}</div>}

      <header className="ox-brief-mission-header">
        <p className="ox-brief-mission-label">Research mission</p>
        <h1 className="ox-brief-mission-title">{brief.topic}</h1>
      </header>

      <section className="ox-brief-block">
        <h2 className="ox-brief-block-title">Core problem statement</h2>
        <div className="ox-brief-block-body ox-brief-block-body-full">
          {brief.problemStatement ? (
            <FormattedResearchText text={brief.problemStatement} className="ox-brief-prose" />
          ) : (
            <p className="ox-brief-muted">Problem framing will appear after the literature pass completes.</p>
          )}
        </div>
      </section>

      <section className="ox-brief-block">
        <h2 className="ox-brief-block-title">Research gap</h2>
        <div className="ox-brief-block-body ox-brief-block-body-full">
          {brief.researchGap ? (
            <FormattedResearchText text={brief.researchGap} className="ox-brief-prose" />
          ) : (
            <p className="ox-brief-muted">Gap synthesis will appear once the corpus is indexed.</p>
          )}
        </div>
      </section>

      {brief.constraints.length > 0 && (
        <section className="ox-brief-block ox-brief-block-constraints">
          <h2 className="ox-brief-block-title">Active constraints</h2>
          <div className="ox-brief-block-body">
            <ul className="ox-brief-constraint-list">
              {brief.constraints.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {brief.noveltyNote && (
        <section className="ox-brief-block">
          <h2 className="ox-brief-block-title">Novelty assessment</h2>
          <div className="ox-brief-block-body ox-brief-block-body-full">
            <FormattedResearchText text={brief.noveltyNote} className="ox-brief-prose" />
          </div>
        </section>
      )}
    </div>
  );
}
