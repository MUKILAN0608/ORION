import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import { buildSystemMethodologyMarkdown } from "../../utils/systemMethodology";
import { refineProse } from "../../utils/refineText";
import { FormattedResearchText } from "./FormattedResearchText";

type Props = {
  result: OrionResult | null;
  loading: boolean;
};

export function MethodologyModule({ result, loading }: Props) {
  const raw = buildSystemMethodologyMarkdown(result);
  const body = refineProse(raw, 16000) || raw;

  if (loading && !result) {
    return (
      <Card title="System methodology" className="ox-span-12 ox-methodology-card" compact>
        <p className="ox-empty">Loading pipeline methodology…</p>
      </Card>
    );
  }

  if (!result) {
    return (
      <Card title="System methodology" className="ox-span-12 ox-methodology-card" compact>
        <p className="ox-empty-hint">
          Run a research mission to view end-to-end methodology: pipeline stages, QIPSR clusters, plan, and
          validation protocol.
        </p>
      </Card>
    );
  }

  if (!body) {
    return (
      <Card title="System methodology" className="ox-span-12 ox-methodology-card" compact>
        <p className="ox-empty-hint">
          Methodology narrative was not returned for this run. Check Outputs after the pipeline completes.
        </p>
      </Card>
    );
  }

  return (
    <Card title="System methodology" className="ox-span-12 ox-methodology-card" compact>
      <p className="ox-methodology-lead">
        End-to-end orchestration steps across the full research pipeline — not literature-only filtering.
      </p>
      <FormattedResearchText text={body} className="ox-methodology-body" />
    </Card>
  );
}
