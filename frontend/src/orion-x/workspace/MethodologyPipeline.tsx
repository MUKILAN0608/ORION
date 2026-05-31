import { useMemo } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  Position,
  type Node,
  type Edge,
  MarkerType,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Activity, Brain, Database, FileText, Gauge, Network, ShieldCheck } from "lucide-react";
import type { OrionResult } from "../../types/orion";
import { PipelineNode } from "./methodology/PipelineNode";

const nodeTypes = { pipeline: PipelineNode };

type Props = {
  result: OrionResult | null;
};

export function MethodologyPipeline({ result }: Props) {
  const blueprint = result?.methodology_blueprint;

  const flow = useMemo(() => {
    const steps = blueprint?.steps || [];
    const iconForKind = (kind?: string) => {
      if (kind === "data") return <Database size={18} />;
      if (kind === "processing") return <FileText size={18} />;
      if (kind === "modeling") return <Brain size={18} />;
      if (kind === "validation") return <ShieldCheck size={18} />;
      if (kind === "deployment") return <Network size={18} />;
      return <Activity size={18} />;
    };

    const nodes: Node[] = steps.map((step, index) => ({
      id: step.id,
      type: "pipeline",
      position: { x: index * 280, y: 50 + ((index % 2) * 120) },
      data: {
        title: step.title,
        description: [step.subtitle, step.description, step.rationale]
          .filter(Boolean)
          .join(" ")
          .slice(0, 520),
        icon: iconForKind(step.kind),
        confidence: step.kind === "deployment" ? 0.9 : step.kind === "validation" ? 0.94 : 0.96,
        active: true,
        pulsing: false,
      },
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
    }));

    const edges: Edge[] = (blueprint?.edges || []).map((edge, index) => ({
      id: `edge-${index}-${edge.source}-${edge.target}`,
      source: edge.source,
      target: edge.target,
      label: edge.label,
      animated: true,
      style: { stroke: "#22d3ee", strokeWidth: 1.8 },
      markerEnd: { type: MarkerType.ArrowClosed, color: "#22d3ee" },
    }));

    return { nodes, edges };
  }, [blueprint]);

  if (!blueprint || !flow.nodes.length) {
    return (
      <div className="ox-meth-loading">
        <span className="ox-spinner" aria-hidden />
        <span>Topic-specific methodology will appear after the planning stage completes.</span>
      </div>
    );
  }

  const cards = [
    {
      title: "Evaluation checks",
      items: blueprint.evaluation_checks || [],
      color: "#22d3ee",
    },
    {
      title: "Deployment touchpoints",
      items: blueprint.deployment_touchpoints || [],
      color: "#34d399",
    },
    {
      title: "Anchor papers",
      items: blueprint.anchor_papers || [],
      color: "#a78bfa",
    },
  ];

  return (
    <div className="ox-meth-pipeline">
      <section className="ox-meth-hero">
        <div className="ox-meth-hero-content">
          <p className="ox-meth-eyebrow">Publication-grade methodology</p>
          <h1 className="ox-meth-hero-title">{blueprint.diagram_title || "Scientific Workflow"}</h1>
          <p className="ox-meth-hero-sub">
            {blueprint.plan_context ||
              "This flowchart reflects the actual research pipeline for the mission rather than the ORION orchestration system."}
          </p>
        </div>
      </section>

      <section className="ox-meth-flow-section">
        <div className="ox-meth-section-head">
          <h2>Methodology flowchart</h2>
          <p>Zoom, pan, and inspect the research workflow, evaluation gates, and deployment path.</p>
        </div>
        <div className="ox-meth-flow-wrap">
          <ReactFlow
            nodes={flow.nodes}
            edges={flow.edges}
            nodeTypes={nodeTypes}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            minZoom={0.2}
            maxZoom={1.4}
            proOptions={{ hideAttribution: true }}
          >
            <Background color="#1e293b" gap={20} />
            <Controls className="ox-meth-flow-controls" />
            <MiniMap className="ox-meth-minimap" nodeColor={() => "#6366f1"} maskColor="rgba(5,8,16,0.85)" />
          </ReactFlow>
        </div>
      </section>

      <section className="ox-meth-layers">
        <div className="ox-meth-section-head">
          <Gauge size={20} />
          <h2>Blueprint checkpoints</h2>
        </div>
        <div className="ox-meth-layers-grid">
          {cards.map((card) => (
            <div key={card.title} className="ox-meth-layer-card" style={{ borderColor: `${card.color}44` }}>
              <span className="ox-meth-layer-dot" style={{ background: card.color }} />
              <h3>{card.title}</h3>
              <ul>
                {card.items.length ? card.items.map((item) => <li key={item}>{item}</li>) : <li>Pending</li>}
              </ul>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
