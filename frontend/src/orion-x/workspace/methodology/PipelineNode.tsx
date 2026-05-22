import { memo } from "react";
import { Handle, Position, type NodeProps } from "@xyflow/react";

type PipelineNodeData = {
  title: string;
  description: string;
  icon: React.ReactNode;
  confidence: number;
  active?: boolean;
  pulsing?: boolean;
};

export const PipelineNode = memo(function PipelineNode({ data }: NodeProps) {
  const d = data as PipelineNodeData;
  const pct = Math.round((d.confidence ?? 0.9) * 100);

  return (
    <div
      className={`ox-meth-node ${d.active ? "active" : ""} ${d.pulsing ? "pulse" : ""}`}
    >
      <Handle type="target" position={Position.Left} className="ox-meth-handle" />
      <div className="ox-meth-node-icon">{d.icon}</div>
      <h4 className="ox-meth-node-title">{d.title}</h4>
      <p className="ox-meth-node-desc">{d.description}</p>
      <div className="ox-meth-node-conf">
        <span className="ox-meth-node-conf-bar" style={{ width: `${pct}%` }} />
        <span className="ox-meth-node-conf-txt">{pct}%</span>
      </div>
      <Handle type="source" position={Position.Right} className="ox-meth-handle" />
    </div>
  );
});
