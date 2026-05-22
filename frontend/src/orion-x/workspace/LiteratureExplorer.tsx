import { Card } from "../ui/Card";
import type { LiteratureRef } from "../../types/orion";
import { LiteratureGalaxy } from "./LiteratureGalaxy";
import { LiteratureClusterChart } from "./LiteratureClusterChart";
import { LiteratureModule } from "./LiteratureModule";

type Props = {
  refs: LiteratureRef[];
  loading: boolean;
  topic: string;
  yearMin: number;
  yearMax: number;
};

export function LiteratureExplorer({ refs, loading, topic, yearMin, yearMax }: Props) {
  return (
    <div className="ox-literature-explorer">
      <div className="ox-literature-visual-grid">
        <Card title="Corpus field" className="ox-lit-galaxy-card" compact>
          <div className="ox-lit-galaxy-host">
            <LiteratureGalaxy
              refs={refs}
              loading={loading}
              topic={topic}
              yearMin={yearMin}
              yearMax={yearMax}
            />
          </div>
        </Card>
        <Card title="Method families (volume)" className="ox-lit-chart-card" compact>
          <LiteratureClusterChart refs={refs} yearMin={yearMin} yearMax={yearMax} />
        </Card>
      </div>
      <LiteratureModule refs={refs} loading={loading} yearMin={yearMin} yearMax={yearMax} />
    </div>
  );
}
