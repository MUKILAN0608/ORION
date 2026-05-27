export type WorkspaceSection =
  | "frontpage"
  | "dashboard"
  | "literature"
  | "methodology"
  | "summary"
  | "export"
  | "diagnostics";

export const WORKSPACE_SECTIONS: Array<{ id: WorkspaceSection; label: string }> = [
  { id: "frontpage", label: "Front Page" },
  { id: "dashboard", label: "KPI Dashboard" },
  { id: "literature", label: "Literature Intelligence" },
  { id: "methodology", label: "Methodology" },
  { id: "summary", label: "Final Summary" },
  { id: "export", label: "Export & Publication" },
];

export function sectionLabel(id: WorkspaceSection): string {
  if (id === "diagnostics") return "Diagnostics";
  return WORKSPACE_SECTIONS.find((s) => s.id === id)?.label ?? id;
}

export function sectionPath(id: WorkspaceSection): string {
  if (id === "frontpage") return "/";
  return `/${id}`;
}

export function sectionFromPath(pathname: string): WorkspaceSection {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  if (normalized === "/") return "frontpage";
  const key = normalized.slice(1) as WorkspaceSection;
  return (
    WORKSPACE_SECTIONS.find((section) => section.id === key)?.id ??
    (key === "diagnostics" ? "diagnostics" : "frontpage")
  );
}
