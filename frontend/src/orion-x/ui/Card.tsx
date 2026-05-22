import type { ReactNode } from "react";

interface CardProps {
  title: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  compact?: boolean;
}

export function Card({ title, action, children, className = "", compact }: CardProps) {
  return (
    <section className={`ox-card ${className}`}>
      <header className="ox-card-header">
        <h3 className="ox-card-title">{title}</h3>
        {action}
      </header>
      <div className={`ox-card-body ${compact ? "compact" : ""}`}>{children}</div>
    </section>
  );
}
