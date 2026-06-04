import { useEffect, useMemo, useRef, useState } from "react";
import cytoscape, { type Core, type LayoutOptions } from "cytoscape";
import fcose from "cytoscape-fcose";
import type { LiteratureRef, OrionResult } from "../../types/orion";
import {
  buildResearchCytoscapeElementsFromResult,
  CLUSTER_PALETTE,
} from "../../utils/researchCytoscapeGraph";
import { literatureGraphFromResult, maxCorpusScale } from "../../utils/literatureGraphContract";
import { GRAPH_EDGE_LEGEND } from "../../utils/literatureConnections";

cytoscape.use(fcose);

const LAYOUT_OPTS: LayoutOptions = {
  name: "fcose",
  quality: "default",
  randomize: true,
  animate: true,
  animationDuration: 480,
  fit: true,
  padding: 56,
  nodeDimensionsIncludeLabels: false,
  nodeRepulsion: 8000,
  idealEdgeLength: (edge: { source: () => { data: (k: string) => string } }) =>
    edge.source().data("kind") === "mission" ? 140 : 90,
  edgeElasticity: 0.35,
  nestingFactor: 0.12,
  gravity: 0.4,
  gravityRange: 3.8,
  numIter: 2800,
  tile: true,
  tilingPaddingVertical: 24,
  tilingPaddingHorizontal: 24,
};

type Props = {
  refs: LiteratureRef[];
  topic: string;
  yearMin: number;
  yearMax: number;
  loading: boolean;
  expanded?: boolean;
  labelMap?: Map<string, string>;
  result?: OrionResult | null;
};

export function ResearchPaperMap({
  refs,
  topic,
  yearMin,
  yearMax,
  loading,
  expanded,
  labelMap,
  result,
}: Props) {
  const hostRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<Core | null>(null);
  const [fullscreen, setFullscreen] = useState(false);
  const [selected, setSelected] = useState<{
    label: string;
    year?: number;
    family?: string;
    citations?: number;
    relevance?: number;
  } | null>(null);

  const contract = useMemo(() => literatureGraphFromResult(result ?? null), [result]);
  const corpusScale = useMemo(() => maxCorpusScale(contract, refs.length), [contract, refs.length]);

  const elements = useMemo(
    () => buildResearchCytoscapeElementsFromResult(refs, topic, yearMin, yearMax, result ?? null, labelMap),
    [refs, topic, yearMin, yearMax, labelMap, result]
  );

  const layoutOpts = useMemo(
    (): LayoutOptions => ({
      ...LAYOUT_OPTS,
      padding: Math.round(48 * corpusScale),
      nodeRepulsion: Math.round(8000 * corpusScale),
      numIter: contract?.layout_hints?.avoid_overlap ? 3400 : 2800,
    }),
    [corpusScale, contract?.layout_hints?.avoid_overlap]
  );

  const runLayout = (cy: Core) => {
    cy.resize();
    const layout = cy.layout(layoutOpts);
    layout.run();
    layout.one("layoutstop", () => cy.fit(undefined, Math.round(48 * corpusScale)));
  };

  const highlightNode = (cy: Core, nodeId: string | null) => {
    cy.nodes().removeClass("labeled dimmed highlighted");
    cy.edges().removeClass("dimmed");
    if (!nodeId) return;
    const node = cy.getElementById(nodeId);
    if (!node.nonempty()) return;
    const hood = node.closedNeighborhood();
    cy.elements().addClass("dimmed");
    hood.removeClass("dimmed");
    node.addClass("highlighted labeled");
    hood.nodes().addClass("labeled");
  };

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;

    if (cyRef.current) {
      cyRef.current.destroy();
      cyRef.current = null;
    }
    if (elements.length < 2) return;

    const clusterStyles = CLUSTER_PALETTE.map((color, i) => ({
      selector: `.node-cluster-${i}`,
      style: {
        width: 56,
        height: 56,
        shape: "round-rectangle" as const,
        "background-color": color,
        "background-opacity": 0.22,
        "border-color": color,
        "border-width": 3,
        color: "#f8fafc",
        "font-size": 9,
        "font-weight": 600 as unknown as number,
        "text-max-width": 128,
        "text-wrap": "wrap" as const,
        "text-opacity": 1,
        "text-valign": "center" as const,
        "text-halign": "center" as const,
        "text-margin-y": 0,
        "box-shadow": `0 0 20px ${color}66`,
      },
    }));

    const cy = cytoscape({
      container: host,
      elements: elements.map((el) => ({ ...el })),
      style: [
        {
          selector: "node",
          style: {
            "background-color": "#1e293b",
            "border-width": 2,
            "border-color": "#475569",
            color: "#e2e8f0",
            "font-size": 8,
            "text-wrap": "ellipsis",
            "text-max-width": 72,
            "text-valign": "bottom",
            "text-margin-y": 5,
            "text-opacity": 0,
            label: "data(label)",
          },
        },
        {
          selector: "node.labeled",
          style: { "text-opacity": 1 },
        },
        {
          selector: "node.dimmed",
          style: { opacity: 0.22 },
        },
        {
          selector: "node.highlighted",
          style: {
            "border-color": "#f8fafc",
            "border-width": 3,
            "z-index": 10,
          },
        },
        {
          selector: ".node-mission",
          style: {
            width: 64,
            height: 64,
            "background-color": "#1e1b4b",
            "border-color": "#a5b4fc",
            "border-width": 3,
            "font-size": 9,
            "font-weight": 700 as unknown as number,
            "text-opacity": 1,
            "text-max-width": 88,
            "text-valign": "center",
            "text-halign": "center",
            "text-margin-y": 0,
            "box-shadow": "0 0 24px #6366f1",
          },
        },
        ...clusterStyles,
        {
          selector: ".node-cluster",
          style: {
            "text-opacity": 1,
          },
        },
        {
          selector: ".node-paper",
          style: {
            width: "mapData(relevance, 0, 1, 14, 32)",
            height: "mapData(relevance, 0, 1, 14, 32)",
            "background-color": "#0f172a",
            "border-color": "#64748b",
          },
        },
        {
          selector: "edge",
          style: {
            width: 1.2,
            "line-color": "#475569",
            "target-arrow-color": "#94a3b8",
            "target-arrow-shape": "triangle",
            "arrow-scale": 1.1,
            "curve-style": "bezier",
            opacity: 0.45,
          },
        },
        {
          selector: "edge.dimmed",
          style: { opacity: 0.06 },
        },
        {
          selector: "edge:not(.dimmed).edge-citation",
          style: {
            "line-color": "#818cf8",
            "target-arrow-color": "#c7d2fe",
            width: 2.2,
            opacity: 0.95,
            "arrow-scale": 1.35,
          },
        },
        {
          selector: "edge:not(.dimmed).edge-hub",
          style: {
            "line-color": "#22d3ee",
            "target-arrow-color": "#67e8f9",
            width: 2.8,
            opacity: 1,
            "arrow-scale": 1.4,
          },
        },
        {
          selector: "edge:not(.dimmed).edge-paper",
          style: {
            "line-color": "#64748b",
            "target-arrow-color": "#cbd5e1",
            width: 1.6,
            opacity: 0.75,
          },
        },
      ],
      minZoom: 0.15,
      maxZoom: 3,
      wheelSensitivity: 0.18,
      boxSelectionEnabled: false,
    });

    cy.on("tap", "node", (evt) => {
      const d = evt.target.data();
      const id = evt.target.id();
      highlightNode(cy, id);
      const clusterName = d.clusterName ? String(d.clusterName) : d.family ? String(d.family) : undefined;
      setSelected({
        label: String(d.label || ""),
        year: typeof d.year === "number" ? d.year : undefined,
        family: clusterName,
        citations: typeof d.citations === "number" ? d.citations : undefined,
        relevance: typeof d.relevance === "number" ? d.relevance : undefined,
      });
    });
    cy.on("tap", (evt) => {
      if (evt.target === cy) {
        highlightNode(cy, null);
        setSelected(null);
      }
    });

    cyRef.current = cy;

    const ro = new ResizeObserver(() => {
      if (cy.destroyed()) return;
      cy.resize();
    });
    ro.observe(host);

    requestAnimationFrame(() => {
      requestAnimationFrame(() => runLayout(cy));
    });

    return () => {
      ro.disconnect();
      cy.destroy();
      cyRef.current = null;
    };
  }, [elements]);

  useEffect(() => {
    const cy = cyRef.current;
    if (!cy || cy.destroyed()) return;
    setTimeout(() => runLayout(cy), 80);
  }, [fullscreen, expanded]);

  const paperCount = elements.filter((e) => e.data.kind === "paper").length;
  const clusterCount = elements.filter((e) => e.data.kind === "cluster").length;
  const clusterLegend = useMemo(() => {
    return elements
      .filter((e) => e.data.kind === "cluster")
      .map((e) => ({
        name: String(e.data.clusterName || e.data.label || ""),
        color: String(e.data.clusterColor || CLUSTER_PALETTE[0]),
      }));
  }, [elements]);
  const isLarge = expanded || fullscreen;

  return (
    <div
      className={`ox-paper-map ox-paper-map-premium ${isLarge ? "ox-paper-map-large" : ""} ${fullscreen ? "ox-paper-map-fs" : ""}`}
    >
      <div className="ox-paper-map-toolbar">
        <div>
          <span className="ox-paper-map-title">Research intelligence mindmap</span>
          <span className="ox-paper-map-meta">
            {loading
              ? "Indexing…"
              : `${paperCount} papers · ${clusterCount} clusters · ${yearMin}–${yearMax}`}
          </span>
          <span className="ox-paper-map-hint">Click a node for labels and details · scroll to zoom · drag to pan</span>
        </div>
        <button type="button" className="ox-btn ox-btn-sm" onClick={() => setFullscreen((f) => !f)}>
          {fullscreen ? "Exit focus" : "Focus view"}
        </button>
      </div>
      <div className="ox-paper-map-body">
        <div ref={hostRef} className="ox-paper-map-cy" role="img" aria-label="Research graph" />
        {selected && (
          <aside className="ox-paper-map-detail">
            <div className="ox-paper-map-detail-label">Selected</div>
            <p className="ox-paper-map-detail-title">{selected.label}</p>
            <div className="ox-paper-map-detail-row">
              {selected.year != null && <span>Year {selected.year}</span>}
              {selected.citations != null && <span>{selected.citations} citations</span>}
              {selected.relevance != null && <span>Rel. {selected.relevance.toFixed(2)}</span>}
            </div>
            {selected.family && (
              <span className="ox-paper-map-detail-meta">Cluster: {selected.family}</span>
            )}
            <p className="ox-paper-map-detail-hint">
              Papers connect to their cluster hub, then to related work within the same methodology strand.
            </p>
          </aside>
        )}
      </div>
      {clusterLegend.length > 0 && (
        <div className="ox-paper-map-clusters">
          {clusterLegend.map((c) => (
            <span key={c.name} className="ox-paper-cluster-chip">
              <span className="ox-paper-cluster-dot" style={{ background: c.color }} aria-hidden />
              <span className="ox-paper-cluster-name">{c.name}</span>
            </span>
          ))}
        </div>
      )}
      <div className="ox-paper-map-legend">
        {GRAPH_EDGE_LEGEND.map((item) => (
          <span key={item.kind} className={`ox-paper-legend-item ox-legend-${item.kind}`}>
            <span className="ox-paper-legend-swatch" aria-hidden />
            <span>{item.label}</span>
          </span>
        ))}
      </div>
      {paperCount === 0 && !loading && (
        <p className="ox-paper-map-empty">
          No papers in the selected year window. Adjust literature years in run settings on the Research page.
        </p>
      )}
    </div>
  );
}
