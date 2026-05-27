import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import { buildOrionViewModels } from "../../utils/orionViewModels";
import { downloadFullReportPdf } from "../../utils/reportExport";
import { ReportSectionView } from "./ReportSectionView";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

export function OutputsModule({ result, topic, refs }: Props) {
  const hasResult = Boolean(result);
  const viewModels = result ? buildOrionViewModels(result) : null;
  const kpis = result?.dashboard_contract?.kpis || [];
  const risk = kpis.find((item) => item.id === "risk")?.value ?? 0;
  const cards = result
    ? [
        {
          title: "Conclusion Summary",
          value: viewModels?.outputs.conclusion || result.research_gap_contract?.summary || "Final summary pending.",
        },
        {
          title: "Scientific Impact",
          value: viewModels?.outputs.impact || String(result.impact_estimate || "Impact outlook pending."),
        },
        {
          title: "Deployment Readiness",
          value:
            viewModels?.outputs.deploymentReadiness ||
            String(
              kpis.find((item) => item.id === "deployment")?.value != null
                ? `${Math.round((kpis.find((item) => item.id === "deployment")?.value || 0) * 100)}%`
                : result.deployment_family_lock?.family || "Deployment readiness pending."
            ),
        },
        {
          title: "Risk Outlook",
          value: viewModels?.outputs.risk || (risk ? `${Math.round(risk * 100)}% scientific risk` : "Risk outlook pending."),
        },
        {
          title: "Future Scope",
          value: viewModels?.outputs.futureScope || String(result.reflection || "Future-scope analysis pending."),
        },
        {
          title: "Commercialization Potential",
          value:
            viewModels?.outputs.commercialization ||
            String(result.publication_readiness || "Commercialization outlook pending."),
        },
      ]
    : [];

  return (
    <div className="ox-outputs-wrap ox-outputs-enterprise">
      <div className="ox-download-bar">
        <div>
          <h3 className="ox-download-title">Final research summary</h3>
          <p className="ox-download-desc">
            Consolidated publication-grade summary with conclusion, limitations, future scope, and
            commercialization context. Export actions now live in the dedicated Export & Publication page.
          </p>
        </div>
        <div className="ox-download-actions">
          <button
            type="button"
            className="ox-btn-primary ox-btn-download-pdf"
            disabled={!hasResult}
            onClick={() => result && downloadFullReportPdf(result, topic, refs)}
          >
            Quick PDF
          </button>
        </div>
      </div>

      {!hasResult ? (
        <Card title="Research outputs" className="ox-span-12" compact>
          <p className="ox-empty-hint">
            Complete a research run or select a session under Past results to view structured outputs.
          </p>
        </Card>
      ) : (
        <>
          <section className="ox-export-grid">
            {cards.map((card) => (
              <article key={card.title} className="ox-export-card">
                <h3>{card.title}</h3>
                <p className="ox-brief-prose">{card.value}</p>
              </article>
            ))}
          </section>
          <ReportSectionView result={result} topic={topic} refs={refs} />
        </>
      )}
    </div>
  );
}
