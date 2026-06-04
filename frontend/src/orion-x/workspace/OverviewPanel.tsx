import type { OrionResult } from "../../types/orion";
import { buildOrionViewModels } from "../../utils/orionViewModels";
import { buildResearchBrief } from "../../utils/researchBrief";
import { FormattedResearchText } from "./FormattedResearchText";

type Props = {
  result: OrionResult | null;
  hasPastResult: boolean;
  topic: string;
  loading: boolean;
  successMsg: string | null;
  constraints: string[];
};

function focusComposer() {
  window.dispatchEvent(new CustomEvent("orion:focus-composer"));
}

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
  const power = result?.power_tier_metrics;
  const gap = result?.research_gap_contract;
  const objectiveCards = (viewModels?.overview.objectives || [
    ...(result?.goals && typeof result.goals === "string" ? [result.goals] : []),
    ...(gap?.benchmark_limitations || []),
  ]).filter(Boolean);

  if (!hasPastResult && !loading) {
    return (
      <div className="ox-workspace-empty">
        <div className="ox-workspace-empty-card">
          <p className="ox-page-eyebrow">Research workspace</p>
          <h2>Start your scientific mission</h2>
          <p>
            Use the mission bar below to define your topic and constraints. ORION will generate a
            domain-locked briefing, literature intelligence, methodology blueprint, and final summary.
          </p>
          <button type="button" className="ox-btn-primary" onClick={focusComposer}>
            Open mission bar
          </button>
        </div>
      </div>
    );
  }

  if (loading && !result) {
    return (
      <div className="ox-workspace-empty">
        <div className="ox-workspace-empty-card">
          <span className="ox-spinner" aria-hidden />
          <p className="ox-home-status">Research in progress…</p>
        </div>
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
            Domain-locked research briefing for the active scientific mission.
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
              <strong>{domain?.primary_domain || domain?.scientific_domain || "Pending classification"}</strong>
            </div>
            <div className="ox-domain-classification-row">
              <span>Subdomain</span>
              <strong>{domain?.subdomain || domain?.subdomain_profile || "Pending subdomain"}</strong>
            </div>
            <div className="ox-domain-classification-row">
              <span>Application Domain</span>
              <strong>{domain?.application_domain || "Pending application domain"}</strong>
            </div>
            {domain?.routing_confidence != null && (
              <div className="ox-domain-classification-row">
                <span>Routing confidence</span>
                <strong>{Math.round(domain.routing_confidence * 100)}%</strong>
              </div>
            )}
            {power?.power_score != null && (
              <div className="ox-domain-classification-row">
                <span>Intelligence power</span>
                <strong>
                  {Math.round(power.power_score)} / 100
                  {power.power_tier ? ` · ${power.power_tier}` : ""}
                </strong>
              </div>
            )}
            {power?.operational_corpus_mean != null && (
              <div className="ox-domain-classification-row">
                <span>Operational corpus fit</span>
                <strong>{Math.round(power.operational_corpus_mean * 100)}%</strong>
              </div>
            )}
            {power?.deep_llm_review_coverage != null && power.deep_llm_review_coverage > 0 && (
              <div className="ox-domain-classification-row">
                <span>Deep LLM review</span>
                <strong>
                  {Math.round(power.deep_llm_review_coverage * 100)}% corpus
                  {power.deep_llm_reviewed_count != null ? ` (${power.deep_llm_reviewed_count} papers)` : ""}
                </strong>
              </div>
            )}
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
