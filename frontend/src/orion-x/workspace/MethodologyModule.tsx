import type { OrionResult } from "../../types/orion";
import { MethodologyPipeline } from "./MethodologyPipeline";

type Props = {
  result: OrionResult | null;
  loading: boolean;
};

export function MethodologyModule({ result, loading }: Props) {
  if (loading && !result) {
    return (
      <div className="ox-meth-loading">
        <span className="ox-spinner" aria-hidden />
        <span>Loading system architecture…</span>
      </div>
    );
  }

  return <MethodologyPipeline result={result} />;
}
