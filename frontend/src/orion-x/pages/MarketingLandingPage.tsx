import { Link, useNavigate } from "react-router-dom";
import { LandingHero } from "../layout/LandingHero";

export function MarketingLandingPage() {
  const navigate = useNavigate();

  return (
    <div className="ox-marketing-shell">
      <header className="ox-marketing-nav">
        <Link to="/" className="ox-marketing-brand">
          <img src="/orion_logo.svg" alt="" width={32} height={32} />
          <span>ORION</span>
        </Link>
        <nav className="ox-marketing-nav-links">
          <a href="#features">Features</a>
          <Link to="/app/brief" className="ox-btn-primary ox-marketing-cta">
            Open workspace
          </Link>
        </nav>
      </header>
      <LandingHero
        onStartResearch={() => navigate("/app/brief")}
        primaryCtaHref="/app/brief"
        secondaryCtaHref="/app/brief"
        primaryCtaLabel="Open workspace"
        secondaryCtaLabel="Start research"
      />
    </div>
  );
}
