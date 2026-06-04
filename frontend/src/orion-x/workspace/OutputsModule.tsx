import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import { buildOrionViewModels } from "../../utils/orionViewModels";
import { ReportSectionView } from "./ReportSectionView";
import { ExportSection } from "./ExportSection";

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
          title: "Scientific contribution",
          value: viewModels?.outputs.conclusion || result.research_gap_contract?.summary || "Contribution summary pending.",
        },
        {
          title: "Novelty summary",
          value: viewModels?.outputs.impact || String(result.novelty_validation || result.novelty || "Novelty analysis pending."),
        },
        {
          title: "Deployment realism",
          value:
            viewModels?.outputs.deploymentReadiness ||
            String(
              result.deployment_realism_narrative ||
                (result as OrionResult & { deployment_family_lock?: { family?: string } }).deployment_family_lock
                  ?.family ||
                "Deployment realism pending."
            ),
        },
        {
          title: "Benchmark realism",
          value:
            result.dataset_benchmark_narrative ||
            (result.benchmark_intelligence?.mandatory_baselines?.length
              ? `${result.benchmark_intelligence.mandatory_baselines.length} mandatory baselines identified`
              : "Benchmark governance pending."),
        },
        {
          title: "Reviewer-grade verdict",
          value: viewModels?.outputs.risk || (risk ? `${Math.round(risk * 100)}% residual scientific risk` : String(result.publication_readiness || "Verdict pending.")),
        },
        {
          title: "Future scope",
          value: viewModels?.outputs.futureScope || String(result.reflection || "Future-scope analysis pending."),
        },
      ]
    : [];

  return (
    <div className="ox-outputs-wrap ox-outputs-enterprise">
      <div className="ox-download-bar">
        <div>
          <h3 className="ox-download-title">Final scientific summary</h3>
          <p className="ox-download-desc">
            Consolidated publication-grade synthesis with contribution, deployment realism, benchmark
            governance, and export-ready deliverables.
          </p>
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
          <ExportSection result={result!} topic={topic} refs={refs} />
        </>
      )}
    </div>
  );
}
