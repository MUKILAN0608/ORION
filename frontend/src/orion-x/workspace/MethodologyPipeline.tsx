import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  Position,
  type Node,
  type Edge,
  MarkerType,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { motion } from "framer-motion";
import {
  FileText,
  Scan,
  Eye,
  Brain,
  Network,
  Bot,
  ShieldCheck,
  Gauge,
  FileOutput,
  Layout,
  Play,
  Layers,
} from "lucide-react";
import type { OrionResult } from "../../types/orion";
import { buildSystemMethodologyMarkdown } from "../../utils/systemMethodology";

import { PipelineNode } from "./methodology/PipelineNode";

const nodeTypes = { pipeline: PipelineNode };

type PipelineStep = {
  id: string;
  title: string;
  desc: string;
  icon: React.ReactNode;
  confidence: number;
};

const STEPS: PipelineStep[] = [
  {
    id: "input",
    title: "Research Inputs",
    desc: "PDFs, papers, mission briefs",
    icon: <FileText size={18} />,
    confidence: 1,
  },
  {
    id: "parse",
    title: "PDF Parsing",
    desc: "Structure & layout extraction",
    icon: <FileText size={18} />,
    confidence: 0.98,
  },
  {
    id: "ocr",
    title: "OCR + Layout",
    desc: "Text regions & figures",
    icon: <Scan size={18} />,
    confidence: 0.96,
  },
  {
    id: "vlm",
    title: "Vision-Language",
    desc: "Multimodal understanding",
    icon: <Eye size={18} />,
    confidence: 0.94,
  },
  {
    id: "embed",
    title: "Semantic Embeddings",
    desc: "Dense vector intelligence",
    icon: <Brain size={18} />,
    confidence: 0.93,
  },
  {
    id: "graph",
    title: "Knowledge Graph",
    desc: "Concept & citation links",
    icon: <Network size={18} />,
    confidence: 0.92,
  },
  {
    id: "agents",
    title: "Multi-Agent Reasoning",
    desc: "Specialist orchestration",
    icon: <Bot size={18} />,
    confidence: 0.91,
  },
  {
    id: "validate",
    title: "Cross-Paper Validation",
    desc: "Consistency & lineage",
    icon: <ShieldCheck size={18} />,
    confidence: 0.9,
  },
  {
    id: "confidence",
    title: "Explainability",
    desc: "Confidence & hallucination guard",
    icon: <Gauge size={18} />,
    confidence: 0.89,
  },
  {
    id: "report",
    title: "Report Generation",
    desc: "Publication-grade synthesis",
    icon: <FileOutput size={18} />,
    confidence: 0.88,
  },
  {
    id: "workspace",
    title: "Research Workspace",
    desc: "Interactive ORION X UI",
    icon: <Layout size={18} />,
    confidence: 0.87,
  },
];

function buildFlow(activeIndex: number): { nodes: Node[]; edges: Edge[] } {
  const gapX = 220;
  const nodes: Node[] = STEPS.map((s, i) => ({
    id: s.id,
    type: "pipeline",
    position: { x: i * gapX, y: 40 },
    data: {
      title: s.title,
      description: s.desc,
      icon: s.icon,
      confidence: s.confidence,
      active: i <= activeIndex,
      pulsing: i === activeIndex,
    },
    sourcePosition: Position.Right,
    targetPosition: Position.Left,
  }));

  const edges: Edge[] = STEPS.slice(0, -1).map((s, i) => ({
    id: `e-${s.id}`,
    source: s.id,
    target: STEPS[i + 1].id,
    animated: i < activeIndex,
    style: {
      stroke: i < activeIndex ? "#22d3ee" : "#334155",
      strokeWidth: i < activeIndex ? 2.5 : 1.2,
    },
    markerEnd: { type: MarkerType.ArrowClosed, color: i < activeIndex ? "#22d3ee" : "#475569" },
  }));

  return { nodes, edges };
}

const LAYERS = [
  {
    name: "Data layer",
    items: ["Research papers", "PDFs", "Scientific corpora"],
    color: "#6366f1",
  },
  {
    name: "Processing layer",
    items: ["OCR", "Layout detection", "Parsing & cleaning"],
    color: "#22d3ee",
  },
  {
    name: "Intelligence layer",
    items: ["Vision-language models", "Embeddings", "Semantic understanding"],
    color: "#a78bfa",
  },
  {
    name: "Reasoning layer",
    items: ["Multi-agent AI", "Cross-paper validation", "Fact consistency"],
    color: "#34d399",
  },
  {
    name: "Output layer",
    items: ["Reports", "Governance analytics", "Knowledge workspace"],
    color: "#fbbf24",
  },
];

type Props = {
  result: OrionResult | null;
};

export function MethodologyPipeline({ result }: Props) {
  const [activeIndex, setActiveIndex] = useState(-1);
  const [playing, setPlaying] = useState(false);
  const liveMd = buildSystemMethodologyMarkdown(result);

  const { nodes: initialNodes, edges: initialEdges } = useMemo(
    () => buildFlow(activeIndex),
    [activeIndex]
  );
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);

  useEffect(() => {
    const { nodes: n, edges: e } = buildFlow(activeIndex);
    setNodes(n);
    setEdges(e);
  }, [activeIndex, setNodes, setEdges]);

  const runPlayback = useCallback(() => {
    setPlaying(true);
    setActiveIndex(-1);
    let i = 0;
    const tick = () => {
      setActiveIndex(i);
      i += 1;
      if (i < STEPS.length) {
        setTimeout(tick, 720);
      } else {
        setPlaying(false);
      }
    };
    setTimeout(tick, 400);
  }, []);

  return (
    <div className="ox-meth-pipeline">
      <section className="ox-meth-hero">
        <div className="ox-meth-hero-bg" aria-hidden />
        <div className="ox-meth-hero-particles" aria-hidden />
        <motion.div
          className="ox-meth-hero-content"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <p className="ox-meth-eyebrow">ORION · System architecture</p>
          <h1 className="ox-meth-hero-title">Research Intelligence Pipeline</h1>
          <p className="ox-meth-hero-sub">
            AI-powered ingestion, semantic reasoning, multi-agent validation, and publication-grade
            synthesis — a neural operating system for scientific discovery.
          </p>
          <button
            type="button"
            className="ox-meth-play-btn"
            onClick={runPlayback}
            disabled={playing}
          >
            <Play size={16} />
            {playing ? "Running pipeline…" : "Run ORION pipeline"}
          </button>
        </motion.div>
      </section>

      <section className="ox-meth-flow-section">
        <div className="ox-meth-section-head">
          <h2>Interactive architecture</h2>
          <p>Zoom, pan, and hover modules — edges animate during playback.</p>
        </div>
        <div className="ox-meth-flow-wrap">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            nodeTypes={nodeTypes}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            minZoom={0.2}
            maxZoom={1.4}
            proOptions={{ hideAttribution: true }}
          >
            <Background color="#1e293b" gap={20} />
            <Controls className="ox-meth-flow-controls" />
            <MiniMap
              className="ox-meth-minimap"
              nodeColor={() => "#6366f1"}
              maskColor="rgba(5,8,16,0.85)"
            />
          </ReactFlow>
        </div>
      </section>

      <section className="ox-meth-layers">
        <div className="ox-meth-section-head">
          <Layers size={20} />
          <h2>System layers</h2>
        </div>
        <div className="ox-meth-layers-grid">
          {LAYERS.map((layer, i) => (
            <motion.div
              key={layer.name}
              className="ox-meth-layer-card"
              initial={{ opacity: 0, y: 16 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.08 }}
              style={{ borderColor: `${layer.color}44` }}
            >
              <span className="ox-meth-layer-dot" style={{ background: layer.color }} />
              <h3>{layer.name}</h3>
              <ul>
                {layer.items.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </motion.div>
          ))}
        </div>
      </section>

      <section className="ox-meth-metrics">
        <div className="ox-meth-section-head">
          <h2>Confidence & explainability</h2>
        </div>
        <div className="ox-meth-metrics-grid">
          {[
            { label: "Ontology lock", value: 98 },
            { label: "Literature purity", value: 94 },
            { label: "Validator override", value: 97 },
            { label: "Hallucination guard", value: 92 },
          ].map((m) => (
            <div key={m.label} className="ox-meth-metric-ring">
              <svg viewBox="0 0 36 36" className="ox-meth-ring-svg">
                <path
                  className="ox-meth-ring-bg"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
                <path
                  className="ox-meth-ring-fill"
                  strokeDasharray={`${m.value}, 100`}
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                />
              </svg>
              <span className="ox-meth-ring-val">{m.value}%</span>
              <span className="ox-meth-ring-lbl">{m.label}</span>
            </div>
          ))}
        </div>
      </section>

      {liveMd && (
        <section className="ox-meth-live">
          <div className="ox-meth-section-head">
            <h2>Live run methodology</h2>
            <p>Steps recorded from your current ORION vNext session.</p>
          </div>
          <pre className="ox-meth-live-md">{liveMd}</pre>
        </section>
      )}
    </div>
  );
}
