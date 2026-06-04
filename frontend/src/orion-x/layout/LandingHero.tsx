import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import {
  BookOpen,
  FlaskConical,
  Lock,
  SearchCheck,
  Sparkles,
  Zap,
} from "lucide-react";

const GRAPH_NODES = [
  { id: "a", x: 18, y: 42, label: "Corpus" },
  { id: "b", x: 38, y: 22, label: "Gap" },
  { id: "c", x: 58, y: 48, label: "Method" },
  { id: "d", x: 78, y: 28, label: "Deploy" },
  { id: "e", x: 48, y: 68, label: "Bench" },
];

const FEATURES = [
  {
    icon: Lock,
    title: "Domain-immutable routing",
    body: "Primary domain, subdomain, and application domain locked to real operational ecosystems.",
  },
  {
    icon: BookOpen,
    title: "Publication-authentic literature",
    body: "Paper-specific novelty, limitations, and methodology lineage — never synthetic clusters.",
  },
  {
    icon: FlaskConical,
    title: "Deployment-aware methodology",
    body: "Interactive architecture flows grounded in benchmark semantics and field workflows.",
  },
  {
    icon: SearchCheck,
    title: "Reviewer-grade synthesis",
    body: "Final summaries with scientific contribution, readiness, and export-ready deliverables.",
  },
];

type Props = {
  onStartResearch?: () => void;
  primaryCtaHref?: string;
  secondaryCtaHref?: string;
  primaryCtaLabel?: string;
  secondaryCtaLabel?: string;
};

export function LandingHero({
  onStartResearch,
  primaryCtaHref = "/app/brief",
  secondaryCtaHref = "/app/brief",
  primaryCtaLabel = "Open workspace",
  secondaryCtaLabel = "Start research",
}: Props) {
  return (
    <div className="ox-landing">
      <section className="ox-landing-hero">
        <div className="ox-landing-hero-bg" aria-hidden>
          <div className="ox-landing-gradient" />
          <div className="ox-landing-grid" />
        </div>

        <div className="ox-landing-hero-inner">
          <motion.div
            className="ox-landing-copy"
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }}
          >
            <p className="ox-landing-eyebrow">
              <Sparkles size={14} />
              Enterprise scientific intelligence
            </p>
            <h1 className="ox-landing-title">
              Generate reviewer-grade
              <span> scientific research intelligence</span>
            </h1>
            <p className="ox-landing-subtitle">
              Domain-locked literature cognition, deployment-realistic methodology, and publication-ready
              synthesis — crafted for funded research teams.
            </p>
            <div className="ox-landing-trust">
              <span className="ox-trust-pill">2,000 domain families</span>
              <span className="ox-trust-pill">Strict immutability</span>
              <span className="ox-trust-pill">Reviewer-grade outputs</span>
            </div>
            <div className="ox-landing-cta">
              <Link to={primaryCtaHref} className="ox-btn-primary ox-landing-cta-primary">
                <Zap size={16} />
                {primaryCtaLabel}
              </Link>
              <Link
                to={secondaryCtaHref}
                className="ox-btn ox-landing-cta-secondary"
                onClick={onStartResearch}
              >
                {secondaryCtaLabel}
              </Link>
            </div>
          </motion.div>

          <motion.div
            className="ox-landing-visual"
            initial={{ opacity: 0, scale: 0.96 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.65, delay: 0.08, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="ox-landing-graph-card">
              <div className="ox-landing-graph-head">
                <span>Live intelligence preview</span>
                <span className="ox-landing-graph-badge">Domain locked</span>
              </div>
              <svg className="ox-landing-graph" viewBox="0 0 100 80" role="img" aria-label="Research graph preview">
                {[
                  ["a", "b"],
                  ["b", "c"],
                  ["c", "d"],
                  ["a", "e"],
                  ["e", "c"],
                ].map(([from, to], i) => {
                  const a = GRAPH_NODES.find((n) => n.id === from)!;
                  const b = GRAPH_NODES.find((n) => n.id === to)!;
                  return (
                    <motion.line
                      key={`${from}-${to}`}
                      x1={a.x}
                      y1={a.y}
                      x2={b.x}
                      y2={b.y}
                      stroke="url(#oxLandingEdge)"
                      strokeWidth="0.6"
                      initial={{ pathLength: 0, opacity: 0 }}
                      animate={{ pathLength: 1, opacity: 0.85 }}
                      transition={{ duration: 0.8, delay: 0.2 + i * 0.08 }}
                    />
                  );
                })}
                <defs>
                  <linearGradient id="oxLandingEdge" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stopColor="#5b8def" />
                    <stop offset="100%" stopColor="#8b5cf6" />
                  </linearGradient>
                </defs>
                {GRAPH_NODES.map((node, i) => (
                  <g key={node.id}>
                    <motion.circle
                      cx={node.x}
                      cy={node.y}
                      r="4.5"
                      fill="var(--ox-surface-raised)"
                      stroke="var(--ox-accent)"
                      strokeWidth="1.2"
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ delay: 0.15 + i * 0.07, type: "spring", stiffness: 260 }}
                    />
                    <text x={node.x} y={node.y + 9} textAnchor="middle" className="ox-landing-node-label">
                      {node.label}
                    </text>
                  </g>
                ))}
              </svg>
              <div className="ox-landing-preview-lines">
                <motion.div
                  className="ox-landing-preview-line"
                  initial={{ width: 0 }}
                  animate={{ width: "88%" }}
                  transition={{ delay: 0.5, duration: 0.6 }}
                />
                <motion.div
                  className="ox-landing-preview-line short"
                  initial={{ width: 0 }}
                  animate={{ width: "62%" }}
                  transition={{ delay: 0.65, duration: 0.6 }}
                />
                <motion.div
                  className="ox-landing-preview-line accent"
                  initial={{ width: 0 }}
                  animate={{ width: "74%" }}
                  transition={{ delay: 0.8, duration: 0.6 }}
                />
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section id="features" className="ox-landing-features">
        <div className="ox-landing-features-head">
          <p className="ox-page-eyebrow">Platform capabilities</p>
          <h2>Scientific intelligence without synthetic noise</h2>
        </div>
        <div className="ox-landing-feature-grid">
          {FEATURES.map((feature, i) => {
            const Icon = feature.icon;
            return (
              <motion.article
                key={feature.title}
                className="ox-landing-feature-card"
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-40px" }}
                transition={{ delay: i * 0.06, duration: 0.45 }}
                whileHover={{ y: -4 }}
              >
                <span className="ox-landing-feature-icon">
                  <Icon size={18} />
                </span>
                <h3>{feature.title}</h3>
                <p>{feature.body}</p>
              </motion.article>
            );
          })}
        </div>
      </section>
    </div>
  );
}
