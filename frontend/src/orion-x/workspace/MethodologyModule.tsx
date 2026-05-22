import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";
import { sanitizeResearchText } from "../../utils/sanitizeReport";
import { refineProse } from "../../utils/refineText";
import { FormattedResearchText } from "./FormattedResearchText";

type Props = {
  result: OrionResult | null;
  loading: boolean;
};

export function MethodologyModule({ result, loading }: Props) {
  const raw = sanitizeResearchText(result?.research_proposal_markdown || "");
  const body = refineProse(raw, 12000) || raw;

  if (loading && !result) {
    return (
      <Card title="Proposed methodology" className="ox-span-12" compact>
        <p className="ox-empty">Loading methodology narrative…</p>
      </Card>
    );
  }

  if (!result) {
    return (
      <Card title="Proposed methodology" className="ox-span-12" compact>
        <p className="ox-empty-hint">
          Run a research mission or open a saved session to view the proposed methodology and protocol.
        </p>
      </Card>
    );
  }

  if (!body) {
    return (
      <Card title="Proposed methodology" className="ox-span-12" compact>
        <p className="ox-empty-hint">
          This run did not return a methodology section. Re-run with clearer constraints or check Outputs.
        </p>
      </Card>
    );
  }

  return (
    <Card title="Proposed methodology" className="ox-span-12 ox-methodology-card" compact>
      <FormattedResearchText text={body} className="ox-methodology-body" />
    </Card>
  );
}
