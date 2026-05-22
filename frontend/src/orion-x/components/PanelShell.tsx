import { useState, type ReactNode } from "react";

interface PanelShellProps {
  title: string;
  children: ReactNode;
  className?: string;
  action?: ReactNode;
  defaultCollapsed?: boolean;
}

export function PanelShell({
  title,
  children,
  className = "",
  action,
  defaultCollapsed = false,
}: PanelShellProps) {
  const [collapsed, setCollapsed] = useState(defaultCollapsed);

  return (
    <section className={`ox-panel ${collapsed ? "collapsed" : ""} ${className}`}>
      <header className="ox-panel-header">
        <div className="ox-panel-title">
          <span className="dot" />
          {title}
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
          {action}
          <button
            type="button"
            className="ox-collapse-btn"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? "Expand panel" : "Collapse panel"}
          >
            {collapsed ? "Expand" : "Collapse"}
          </button>
        </div>
      </header>
      {!collapsed && <div className="ox-panel-body">{children}</div>}
    </section>
  );
}
