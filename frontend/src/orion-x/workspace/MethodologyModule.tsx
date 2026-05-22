import { Card } from "../ui/Card";
import type { OrionResult } from "../../types/orion";

type Props = {
  result: OrionResult | null;
  loading: boolean;
};

export function MethodologyModule({ result, loading }: Props) {
  const body = result?.research_proposal_markdown?.trim();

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
          This run did not return a methodology section. Check Outputs for other narrative sections, or re-run
          with adjusted constraints.
        </p>
      </Card>
    );
  }

  return (
    <Card title="Proposed methodology" className="ox-span-12" compact>
      <article className="ox-methodology-body">
        <pre className="ox-methodology-pre">{body}</pre>
      </article>
    </Card>
  );
}
