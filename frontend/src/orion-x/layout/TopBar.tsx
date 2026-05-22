
import { useTheme } from "../../context/ThemeContext";

const NAV = ["Research", "Agents", "Intelligence", "Analytics", "Infrastructure", "Governance"] as const;

type Props = {
  apiOk: boolean | null;
  loading: boolean;
  activeTab: string;
  onTabChange: (t: string) => void;
  workspaceLabel: string;
  searchQuery: string;
  onSearchChange: (q: string) => void;
};

export function TopBar({
  apiOk, loading, activeTab, onTabChange, workspaceLabel, searchQuery, onSearchChange,
}: Props) {
  const { theme, toggleTheme } = useTheme();
  const statusClass = apiOk === false ? "offline" : loading ? "busy" : "";
  const statusLabel = apiOk === false ? "Offline" : loading ? "Running" : apiOk ? "Operational" : "Connecting";

  return (
    <header className="ox-topbar">
      <div className="ox-brand">
        <div className="ox-brand-icon">OX</div>
        <div className="ox-brand-text">
          <strong>ORION X</strong>
          <span>Autonomous Scientific Intelligence Cloud</span>
        </div>
      </div>
      <div className="ox-topbar-divider" />
      <div className="ox-workspace-select" title="Current workspace">{workspaceLabel || "No workspace"}</div>
      <div className="ox-search-wrap">
        <input
          type="search"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Search research, agents, memory…"
          aria-label="Global search"
        />
      </div>
      <nav className="ox-nav-pills" aria-label="Primary">
        {NAV.map((tab) => (
          <button key={tab} type="button" className={`ox-nav-pill ${activeTab === tab ? "active" : ""}`} onClick={() => onTabChange(tab)}>
            {tab}
          </button>
        ))}
      </nav>
      <div className="ox-topbar-end">
        <span className={`ox-status-chip ${statusClass}`}><span className="dot" />{statusLabel}</span>
        <button type="button" className="ox-btn">Alerts</button>
        <button type="button" className="ox-btn" onClick={toggleTheme}>{theme === "dark" ? "Light" : "Dark"}</button>
        <button type="button" className="ox-btn">Account</button>
      </div>
    </header>
  );
}
