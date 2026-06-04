import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { LiteratureRef } from "../../types/orion";
import {
  buildLiteratureGalaxy,
  type GalaxyEdge,
  type GalaxyNode,
} from "../../utils/literatureGalaxyLayout";

type Props = {
  refs: LiteratureRef[];
  loading: boolean;
  topic: string;
  yearMin: number;
  yearMax: number;
};

type Particle = { x: number; y: number; vx: number; vy: number; life: number; a: number };

function kindColor(kind: GalaxyNode["kind"]): string {
  switch (kind) {
    case "paper":
      return "#7eb8ff";
    case "methodology":
      return "#a78bfa";
    case "dataset":
      return "#34d399";
    case "benchmark":
      return "#fbbf24";
    case "domain":
      return "#22d3ee";
    case "model":
      return "#fb7185";
    case "author":
      return "#94a3b8";
    default:
      return "#94a3b8";
  }
}

export function LiteratureGalaxy({ refs, loading, topic, yearMin, yearMax }: Props) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [filter, setFilter] = useState("");
  const [zoom, setZoom] = useState(0.42);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const dragRef = useRef<{ active: boolean; sx: number; sy: number; px: number; py: number } | null>(
    null
  );
  const particlesRef = useRef<Particle[]>([]);
  const timeRef = useRef(0);
  const galaxyStateRef = useRef({ pan, zoom, selectedId });
  galaxyStateRef.current = { pan, zoom, selectedId };

  const filteredRefs = useMemo(() => {
    const q = filter.trim().toLowerCase();
    if (!q) return refs;
    return refs.filter((r) => {
      const t = (r.title || "").toLowerCase();
      const m = (r.methodology || "").toLowerCase();
      return t.includes(q) || m.includes(q);
    });
  }, [refs, filter]);

  const { nodes, edges } = useMemo(
    () => buildLiteratureGalaxy(filteredRefs, yearMin, yearMax),
    [filteredRefs, yearMin, yearMax]
  );

  const selected = useMemo(
    () => (selectedId ? nodes.find((n) => n.id === selectedId) ?? null : null),
    [nodes, selectedId]
  );

  const selectedRef = useMemo(() => {
    if (!selected) return null;
    return filteredRefs[selected.refIndex] ?? null;
  }, [selected, filteredRefs]);

  const insights = useMemo(() => {
    const out: string[] = [];
    const papers = nodes.filter((n) => n.kind === "paper");
    if (papers.length >= 3) out.push("Emerging trend cluster forming");
    if (nodes.some((n) => n.contradiction)) out.push("Contradictory findings detected in corpus");
    if (edges.some((e) => e.kind === "semantic")) out.push("Hidden methodological bridges inferred");
    if (papers.length >= 5 && new Set(papers.map((p) => p.clusterId)).size >= 3)
      out.push("Multi-domain research gap surface");
    if (out.length === 0 && papers.length > 0) out.push("Semantic constellation stable — explore connections");
    return out.slice(0, 4);
  }, [nodes, edges]);

  const resizeCanvas = useCallback(() => {
    const canvas = canvasRef.current;
    const wrap = wrapRef.current;
    if (!canvas || !wrap) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const { width, height } = wrap.getBoundingClientRect();
    canvas.width = Math.max(320, width * dpr);
    canvas.height = Math.max(400, height * dpr);
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
  }, []);

  useEffect(() => {
    resizeCanvas();
    const ro = new ResizeObserver(() => resizeCanvas());
    if (wrapRef.current) ro.observe(wrapRef.current);
    window.addEventListener("resize", resizeCanvas);
    return () => {
      ro.disconnect();
      window.removeEventListener("resize", resizeCanvas);
    };
  }, [resizeCanvas]);

  useEffect(() => {
    const P = particlesRef.current;
    P.length = 0;
    for (let i = 0; i < 80; i++) {
      P.push({
        x: Math.random() * 2000 - 1000,
        y: Math.random() * 2000 - 1000,
        vx: (Math.random() - 0.5) * 0.4,
        vy: (Math.random() - 0.5) * 0.4,
        life: Math.random(),
        a: Math.random() * 0.5 + 0.1,
      });
    }
  }, []);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    let raf = 0;
    let cancelled = false;

    const draw = () => {
      if (cancelled) return;
      timeRef.current += 0.016;
      const t = timeRef.current;
      const dpr = canvas.width / (canvas.getBoundingClientRect().width || 1);
      const w = canvas.width / dpr;
      const h = canvas.height / dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      const { pan, zoom, selectedId } = galaxyStateRef.current;
      const cx = w / 2 + pan.x;
      const cy = h / 2 + pan.y;
      const z = zoom;

      const g = ctx.createRadialGradient(w * 0.35, h * 0.2, 0, w * 0.5, h * 0.5, Math.max(w, h));
      g.addColorStop(0, "rgba(30, 58, 138, 0.35)");
      g.addColorStop(0.35, "rgba(5, 6, 12, 0.92)");
      g.addColorStop(1, "#020308");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);

      ctx.strokeStyle = "rgba(91, 141, 239, 0.06)";
      ctx.lineWidth = 1;
      const grid = 48;
      for (let x = ((pan.x * 0.02) % grid) + grid; x < w; x += grid) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.lineTo(x, h);
        ctx.stroke();
      }
      for (let y = ((pan.y * 0.02) % grid) + grid; y < h; y += grid) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      const worldToScreen = (wx: number, wy: number) => ({
        sx: cx + wx * z,
        sy: cy + wy * z,
      });

      const P = particlesRef.current;
      for (const p of P) {
        p.x += p.vx;
        p.y += p.vy;
        if (Math.abs(p.x) > 900) p.vx *= -1;
        if (Math.abs(p.y) > 900) p.vy *= -1;
        const { sx, sy } = worldToScreen(p.x, p.y);
        if (sx < -20 || sy < -20 || sx > w + 20 || sy > h + 20) continue;
        ctx.fillStyle = `rgba(147, 197, 255, ${p.a * (0.5 + 0.5 * Math.sin(t * 2 + p.life * 10))})`;
        ctx.beginPath();
        ctx.arc(sx, sy, 1.2, 0, Math.PI * 2);
        ctx.fill();
      }

      const nodeMap = new Map(nodes.map((n) => [n.id, n]));

      const drawEdge = (e: GalaxyEdge) => {
        const a = nodeMap.get(e.from);
        const b = nodeMap.get(e.to);
        if (!a || !b) return;
        const A = worldToScreen(a.x, a.y);
        const B = worldToScreen(b.x, b.y);
        ctx.beginPath();
        if (e.kind === "semantic") {
          const mx = (A.sx + B.sx) / 2 + 20 * Math.sin(t + e.from.length);
          const my = (A.sy + B.sy) / 2 + 20 * Math.cos(t + e.to.length);
          ctx.moveTo(A.sx, A.sy);
          ctx.quadraticCurveTo(mx, my, B.sx, B.sy);
          ctx.strokeStyle = `rgba(139, 92, 246, ${0.15 + 0.1 * Math.sin(t * 3)})`;
          ctx.lineWidth = 1.2;
          ctx.stroke();
        } else if (e.kind === "contradiction") {
          ctx.setLineDash([4, 4]);
          ctx.moveTo(A.sx, A.sy);
          ctx.lineTo(B.sx, B.sy);
          ctx.strokeStyle = "rgba(248, 113, 113, 0.55)";
          ctx.lineWidth = 1.5;
          ctx.stroke();
          ctx.setLineDash([]);
        } else if (e.kind === "citation") {
          ctx.moveTo(A.sx, A.sy);
          ctx.lineTo(B.sx, B.sy);
          ctx.strokeStyle = "rgba(148, 163, 184, 0.35)";
          ctx.lineWidth = 1;
          ctx.stroke();
        } else if (e.kind === "dataset") {
          ctx.strokeStyle = "rgba(52, 211, 153, 0.4)";
          ctx.lineWidth = 1;
          ctx.moveTo(A.sx, A.sy);
          ctx.lineTo(B.sx, B.sy);
          ctx.stroke();
          ctx.beginPath();
          ctx.moveTo(A.sx + 2, A.sy);
          ctx.lineTo(B.sx + 2, B.sy);
          ctx.stroke();
        } else {
          ctx.moveTo(A.sx, A.sy);
          ctx.lineTo(B.sx, B.sy);
          const phase = (t * 2 + e.from.charCodeAt(2)) % (Math.PI * 2);
          ctx.strokeStyle = `rgba(94, 234, 212, ${0.25 + 0.15 * Math.sin(phase)})`;
          ctx.lineWidth = 1.2;
          ctx.stroke();
        }
      };

      edges.forEach(drawEdge);

      for (const n of nodes) {
        const { sx, sy } = worldToScreen(n.x, n.y);
        const pulse = 1 + 0.06 * Math.sin(t * 3 + n.pulse * 10);
        const R = n.r * z * pulse;
        if (sx < -R * 3 || sy < -R * 3 || sx > w + R * 3 || sy > h + R * 3) continue;

        const glow = ctx.createRadialGradient(sx, sy, 0, sx, sy, R * 2.8);
        const col = kindColor(n.kind);
        glow.addColorStop(0, col + "99");
        glow.addColorStop(0.45, col + "33");
        glow.addColorStop(1, "transparent");
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(sx, sy, R * 2.8, 0, Math.PI * 2);
        ctx.fill();

        if (n.kind === "paper") {
          ctx.strokeStyle = `rgba(255,255,255,${0.12 + n.relevance * 0.2})`;
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.arc(sx, sy, R + 6 * z, 0, Math.PI * 2 * Math.min(1, n.citations / 200));
          ctx.stroke();
        }

        ctx.beginPath();
        ctx.arc(sx, sy, R, 0, Math.PI * 2);
        ctx.fillStyle = n.kind === "paper" ? "rgba(15, 23, 42, 0.88)" : "rgba(15, 23, 42, 0.75)";
        ctx.fill();
        ctx.strokeStyle = selectedId === n.id ? "#fff" : col + "cc";
        ctx.lineWidth = selectedId === n.id ? 2.5 : 1.2;
        ctx.stroke();

        if (z > 0.35 && n.kind === "paper") {
          ctx.fillStyle = "rgba(226, 232, 240, 0.9)";
          ctx.font = `${Math.max(8, 9 * z)}px Inter, system-ui, sans-serif`;
          const words = n.label.split(/\s+/).slice(0, 6).join(" ");
          ctx.fillText(words.length > 42 ? words.slice(0, 40) + "…" : words, sx - R, sy - R - 8);
        }
      }

      raf = requestAnimationFrame(draw);
    };

    raf = requestAnimationFrame(draw);
    return () => {
      cancelled = true;
      cancelAnimationFrame(raf);
    };
  }, [nodes, edges]);

  const onWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    const dz = e.deltaY > 0 ? -0.04 : 0.04;
    setZoom((z) => Math.min(1.35, Math.max(0.22, z + dz)));
  };

  const onMouseDown = (e: React.MouseEvent) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const { pan, zoom } = galaxyStateRef.current;
    const cx = rect.width / 2 + pan.x;
    const cy = rect.height / 2 + pan.y;
    const z = zoom;

    let hit: GalaxyNode | null = null;
    for (const n of [...nodes].reverse()) {
      const sx = cx + n.x * z;
      const sy = cy + n.y * z;
      if (Math.hypot(mx - sx, my - sy) < n.r * z + 6) {
        hit = n;
        break;
      }
    }
    if (hit) {
      setSelectedId((prev) => (prev === hit!.id ? null : hit!.id));
      return;
    }
    setSelectedId(null);
    dragRef.current = { active: true, sx: e.clientX, sy: e.clientY, px: pan.x, py: pan.y };
  };

  const onMouseMove = (e: React.MouseEvent) => {
    const d = dragRef.current;
    if (!d?.active) return;
    setPan({
      x: d.px + (e.clientX - d.sx),
      y: d.py + (e.clientY - d.sy),
    });
  };

  const endDrag = () => {
    if (dragRef.current) dragRef.current.active = false;
  };

  return (
    <div className="ox-galaxy-root" ref={wrapRef}>
      <canvas
        ref={canvasRef}
        className="ox-galaxy-canvas"
        onWheel={onWheel}
        onMouseDown={onMouseDown}
        onMouseMove={onMouseMove}
        onMouseUp={endDrag}
        onMouseLeave={endDrag}
      />

      <aside className="ox-galaxy-sidebar" aria-label="Exploration controls">
        <div className="ox-galaxy-brand">ORION · literature field</div>
        <label className="ox-galaxy-label">Semantic search</label>
        <input
          className="ox-galaxy-input"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Filter literature…"
        />
        <p className="ox-galaxy-hint">
          Scroll to zoom · drag to pan · adjust year span above · click a node for detail.
        </p>
        {loading && <div className="ox-galaxy-loading">Retrieving literature field…</div>}
      </aside>

      <div className="ox-galaxy-insights" aria-live="polite">
        {insights.map((msg, i) => (
          <div key={i} className="ox-galaxy-card">
            <span className="ox-galaxy-card-dot" />
            {msg}
          </div>
        ))}
      </div>

      {selected && selectedRef && (
        <aside className="ox-galaxy-detail" aria-label="Selected literature">
          <button type="button" className="ox-galaxy-close" onClick={() => setSelectedId(null)} aria-label="Close">
            ×
          </button>
          <div className="ox-galaxy-detail-kind">{selected.kind === "paper" ? "Literature" : selected.kind}</div>
          <h3>{selectedRef.title || "Untitled"}</h3>
          <div className="ox-galaxy-metrics">
            <span>Novelty {Math.round(selected.novelty * 100)}%</span>
            <span>Citations {selected.citations}</span>
            <span>Relevance {selected.relevance.toFixed(2)}</span>
            <span>Year {selected.year}</span>
          </div>
          <p className="ox-galaxy-abstract">
            {(selectedRef.methodology || "Methodology and findings will appear after corpus enrichment.").slice(
              0,
              420
            )}
          </p>
          {selectedRef.url && (
            <a className="ox-galaxy-link" href={selectedRef.url} target="_blank" rel="noopener noreferrer">
              Open source
            </a>
          )}
        </aside>
      )}

      <div className="ox-galaxy-topic">{topic}</div>
    </div>
  );
}
