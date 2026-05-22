import { useTheme } from "../../context/ThemeContext";

const NAV_TABS = [
  "Research",
  "Agents",
  "Intelligence",
  "Analytics",
  "Infrastructure",
  "Marketplace",
  "Team Cloud",
  "Governance",
] as const;

interface GlobalHeaderProps {
  apiOk: boolean | null;
  activeTab: string;
  onTabChange: (tab: string) => void;
  workspaceLabel: string;
  searchQuery: string;
  onSearchChange: (q: string) => void;
}

export function GlobalHeader({
  apiOk,
  activeTab,
  onTabChange,
  workspaceLabel,
  searchQuery,
  onSearchChange,
}: GlobalHeaderProps) {
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="ox-header">
      <div className="ox-logo">
        <div className="ox-logo-mark">OX</div>
        <div className="ox-logo-text">
          <h1>ORION X</h1>
          <span>Autonomous Scientific Intelligence Cloud</span>
        </div>
      </div>

      <div className="ox-workspace" title="Current workspace">
        {workspaceLabel || "No active workspace"}
      </div>

      <div className="ox-search">
        <input
          type="search"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Semantic search across research, agents, memory"
          aria-label="Semantic search"
        />
      </div>

      <nav className="ox-nav" aria-label="Main navigation">
        {NAV_TABS.map((tab) => (
          <button
            key={tab}
            type="button"
            className={`ox-nav-tab ${activeTab === tab ? "active" : ""}`}
            onClick={() => onTabChange(tab)}
          >
            {tab}
          </button>
        ))}
      </nav>

      <div className="ox-header-actions">
        <span
          className={`ox-status-dot ${apiOk === false ? "offline" : ""}`}
          title={apiOk ? "API connected" : "API offline"}
        />
        <span className="ox-api-label">
          {apiOk === null ? "Connecting" : apiOk ? "Online" : "Offline"}
        </span>
        <button type="button" className="ox-text-btn" aria-label="Notifications">
          Alerts
        </button>
        <button
          type="button"
          className="ox-text-btn"
          onClick={toggleTheme}
          aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
        >
          {theme === "dark" ? "Light" : "Dark"}
        </button>
        <button type="button" className="ox-text-btn" aria-label="Account">
          Account
        </button>
      </div>
    </header>
  );
}
