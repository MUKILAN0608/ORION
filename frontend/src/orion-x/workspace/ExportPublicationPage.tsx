import type { LiteratureRef, OrionResult } from "../../types/orion";
import { ExportSection } from "./ExportSection";

type Props = {
  result: OrionResult | null;
  topic: string;
  refs: LiteratureRef[];
};

/** @deprecated Export lives inside Final Summary — kept for backward-compatible imports. */
export function ExportPublicationPage({ result, topic, refs }: Props) {
  if (!result) {
    return (
      <div className="ox-export-page">
        <div className="ox-export-hero">
          <h2>Export deliverables</h2>
          <p>Run a research session, then open Final Summary for publication exports.</p>
        </div>
      </div>
    );
  }
  return <ExportSection result={result} topic={topic} refs={refs} />;
}
