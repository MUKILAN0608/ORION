import { useEffect, useState } from "react";
import type { OrionResult } from "../../types/orion";
import type { LiteratureRef } from "../../types/orion";
import { buildEnterpriseOutputSections } from "../../utils/extractOutputSections";
import { FormattedResearchText } from "./FormattedResearchText";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

export function ReportSectionView({ result, topic }: Props) {
  const sections = result ? buildEnterpriseOutputSections(result) : [];
  const [activeId, setActiveId] = useState("");

  useEffect(() => {
    if (sections.length && !sections.some((s) => s.id === activeId)) {
      setActiveId(sections[0].id);
    }
  }, [sections, activeId]);

  const active = sections.find((s) => s.id === activeId) ?? sections[0];

  if (!result || sections.length === 0) {
    return (
      <p className="ox-empty-hint">
        Enterprise output sections will appear after a completed research run.
      </p>
    );
  }

  return (
    <div className="ox-report-sections ox-report-enterprise">
      <nav className="ox-report-tabs" aria-label="Output sections">
        {sections.map((s) => (
          <button
            key={s.id}
            type="button"
            className={`ox-report-tab ${activeId === s.id ? "active" : ""}`}
            onClick={() => setActiveId(s.id)}
          >
            {s.title}
          </button>
        ))}
      </nav>

      <article className="ox-report-panel">
        <header className="ox-report-panel-header">
          <div>
            <h3>{active?.title}</h3>
            <p className="ox-report-panel-sub">{topic}</p>
          </div>
        </header>
        <div className="ox-report-panel-body">
          {active?.body ? (
            <FormattedResearchText text={active.body} className="ox-report-content" />
          ) : (
            <p className="ox-empty-hint">No content for this section.</p>
          )}
        </div>
      </article>
    </div>
  );
}
