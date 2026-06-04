import { BookOpen, FileText, FlaskConical, SearchCheck } from "lucide-react";
import { WORKSPACE_SECTIONS, type WorkspaceSection } from "../navigation";

const ICONS: Record<WorkspaceSection, typeof FileText> = {
  frontpage: FileText,
  literature: BookOpen,
  methodology: FlaskConical,
  summary: SearchCheck,
  diagnostics: SearchCheck,
};

type Props = {
  activeSection: WorkspaceSection;
  onSectionChange: (section: WorkspaceSection | "diagnostics") => void;
};

export function MobileBottomNav({ activeSection, onSectionChange }: Props) {
  return (
    <nav className="ox-mobile-bottom-nav" aria-label="Workspace navigation">
      {WORKSPACE_SECTIONS.map((item) => {
        const Icon = ICONS[item.id];
        return (
          <button
            key={item.id}
            type="button"
            className={`ox-mobile-bottom-item ${activeSection === item.id ? "active" : ""}`}
            onClick={() => onSectionChange(item.id)}
            aria-current={activeSection === item.id ? "page" : undefined}
          >
            <Icon size={18} />
            <span>{item.shortLabel ?? item.label}</span>
          </button>
        );
      })}
    </nav>
  );
}
