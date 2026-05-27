import type { OrionResult } from "../../types/orion";
import { buildOrionViewModels } from "../../utils/orionViewModels";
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
  const viewModels = result ? buildOrionViewModels(result) : null;
  const domain = result?.domain_intelligence;
  const gap = result?.research_gap_contract;
  const objectiveCards = (viewModels?.overview.objectives || [
    ...(result?.goals && typeof result.goals === "string" ? [result.goals] : []),
    ...(gap?.benchmark_limitations || []),
  ]).filter(Boolean);

  if (!hasPastResult && !loading) {
    return (
      <div className="ox-home-hero ox-home-hero-enterprise">
        <img src={LOGO} alt="" className="ox-home-logo" width={88} height={88} />
        <h1 className="ox-home-title">ORION</h1>
        <p className="ox-home-tagline">Enterprise scientific intelligence workspace</p>
        <p className="ox-home-hint">
          Define a mission, constraints, and objectives to generate a domain-locked research briefing,
          KPI dashboard, literature graph, methodology blueprint, and publication package.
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
    <div className="ox-frontpage">
      {successMsg && <div className="ox-alert ox-alert-success ox-alert-compact">{successMsg}</div>}

      <section className="ox-frontpage-hero">
        <div>
          <p className="ox-page-eyebrow">Scientific briefing</p>
          <h1 className="ox-brief-mission-title">{brief.topic}</h1>
          <p className="ox-frontpage-subtitle">
            Premium research briefing surface for the active scientific mission.
          </p>
        </div>
      </section>

      <section className="ox-frontpage-grid">
        <article className="ox-frontpage-card ox-frontpage-card-wide">
          <h2>Research Topic</h2>
          <FormattedResearchText
            text={
              viewModels?.overview.problemStatement ||
              brief.problemStatement ||
              "Problem framing will appear after the literature pass completes."
            }
            className="ox-brief-prose"
          />
        </article>

        <article className="ox-frontpage-card">
          <h2>Domain Classification</h2>
          <div className="ox-domain-classification-block">
            <div className="ox-domain-classification-row">
              <span>Primary Domain</span>
              <strong>{domain?.primary_domain || domain?.scientific_domain || "Pending domain classification"}</strong>
            </div>
            <div className="ox-domain-classification-row">
              <span>Secondary Domain</span>
              <strong>{domain?.secondary_domain || domain?.scientific_domain || "Pending secondary domain"}</strong>
            </div>
            <div className="ox-domain-classification-row">
              <span>Subdomain</span>
              <strong>{domain?.subdomain || domain?.subdomain_profile || "Pending subdomain"}</strong>
            </div>
            <div className="ox-domain-classification-row">
              <span>Application Domain</span>
              <strong>{domain?.application_domain || "Pending application domain"}</strong>
            </div>
          </div>
        </article>

        <article className="ox-frontpage-card">
          <h2>Research Constraints</h2>
          {brief.constraints.length ? (
            <ul className="ox-frontpage-list">
              {brief.constraints.map((c, i) => (
                <li key={i}>{c}</li>
              ))}
            </ul>
          ) : (
            <p className="ox-brief-muted">No explicit constraints were provided for this mission.</p>
          )}
        </article>

        <article className="ox-frontpage-card ox-frontpage-card-critical">
          <h2>Research Gap</h2>
          <FormattedResearchText
            text={gap?.summary || brief.researchGap || "Gap synthesis will appear once the corpus is indexed."}
            className="ox-brief-prose"
          />
        </article>

        <article className="ox-frontpage-card">
          <h2>Objectives of the Study</h2>
          <ul className="ox-frontpage-list">
            {objectiveCards.slice(0, 4).map((item, i) => (
              <li key={i}>{item}</li>
            ))}
            {objectiveCards.length === 0 && <li>Objectives will populate once the planning stage completes.</li>}
          </ul>
        </article>
      </section>
    </div>
  );
}
