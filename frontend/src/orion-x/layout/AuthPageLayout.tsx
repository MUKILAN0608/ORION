import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import type { ReactNode } from "react";

type Props = {
  title: string;
  subtitle: string;
  children: ReactNode;
  footer?: ReactNode;
};

export function AuthPageLayout({ title, subtitle, children, footer }: Props) {
  return (
    <div className="ox-auth-page">
      <div className="ox-auth-page-bg" aria-hidden>
        <div className="ox-auth-page-gradient" />
        <div className="ox-auth-page-grid" />
      </div>

      <header className="ox-auth-page-header">
        <Link to="/" className="ox-auth-page-brand">
          <img src="/orion_logo.png" alt="" width={36} height={36} />
          <span>ORION</span>
        </Link>
        <nav className="ox-auth-page-nav">
          <Link to="/sign-in">Sign in</Link>
          <Link to="/register" className="ox-auth-page-nav-cta">
            Get started
          </Link>
        </nav>
      </header>

      <main className="ox-auth-page-main">
        <motion.div
          className="ox-auth-page-card"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
        >
          <div className="ox-auth-page-card-head">
            <h1>{title}</h1>
            <p>{subtitle}</p>
          </div>
          {children}
          {footer && <div className="ox-auth-page-card-foot">{footer}</div>}
        </motion.div>

        <aside className="ox-auth-page-aside">
          <p className="ox-auth-page-aside-eyebrow">Scientific intelligence</p>
          <h2>Reviewer-grade research, domain-locked by design.</h2>
          <ul>
            <li>2,000 operational domain families</li>
            <li>Publication-authentic literature cognition</li>
            <li>Deployment-realistic methodology flows</li>
            <li>Export-ready scientific summaries</li>
          </ul>
        </aside>
      </main>
    </div>
  );
}
