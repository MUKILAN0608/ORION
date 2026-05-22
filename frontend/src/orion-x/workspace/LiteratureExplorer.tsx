import { useMemo } from "react";
import type { LiteratureRef, OrionResult } from "../../types/orion";
import { buildClusterLabelMap } from "../../utils/clusterLabels";
import { LiteratureModule } from "./LiteratureModule";
import { ResearchPaperMap } from "./ResearchPaperMap";

type Props = {
  refs: LiteratureRef[];
  loading: boolean;
  topic: string;
  yearMin: number;
  yearMax: number;
  result?: OrionResult | null;
};

export function LiteratureExplorer({ refs, loading, topic, yearMin, yearMax, result }: Props) {
  const labelMap = useMemo(() => buildClusterLabelMap(result ?? null), [result]);

  return (
    <div className="ox-literature-explorer ox-literature-polished">
      <ResearchPaperMap
        refs={refs}
        loading={loading}
        topic={topic}
        yearMin={yearMin}
        yearMax={yearMax}
        labelMap={labelMap}
        expanded
      />
      <LiteratureModule
        refs={refs}
        loading={loading}
        yearMin={yearMin}
        yearMax={yearMax}
        topic={topic}
        labelMap={labelMap}
      />
    </div>
  );
}
