export type WorkspaceSection =
  | "frontpage"
  | "literature"
  | "methodology"
  | "summary"
  | "diagnostics";

/** @deprecated Legacy routes redirect to summary or frontpage */
export type LegacyWorkspaceSection = "dashboard" | "export";

export const WORKSPACE_SECTIONS: Array<{
  id: WorkspaceSection;
  label: string;
  shortLabel?: string;
}> = [
  { id: "frontpage", label: "Research Brief", shortLabel: "Brief" },
  { id: "literature", label: "Literature Intelligence", shortLabel: "Literature" },
  { id: "methodology", label: "Methodology", shortLabel: "Method" },
  { id: "summary", label: "Final Summary", shortLabel: "Summary" },
];

export function sectionLabel(id: WorkspaceSection | LegacyWorkspaceSection | "diagnostics"): string {
  if (id === "diagnostics") return "Diagnostics";
  if (id === "dashboard") return "KPI Dashboard";
  if (id === "export") return "Export & Publication";
  return WORKSPACE_SECTIONS.find((s) => s.id === id)?.label ?? id;
}

export function sectionPath(id: WorkspaceSection | "diagnostics"): string {
  if (id === "frontpage") return "/";
  if (id === "diagnostics") return "/diagnostics";
  return `/${id}`;
}

export function sectionFromPath(pathname: string): WorkspaceSection | "diagnostics" {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  if (normalized === "/") return "frontpage";
  const key = normalized.slice(1);
  if (key === "diagnostics") return "diagnostics";
  if (key === "dashboard" || key === "export") return "summary";
  return WORKSPACE_SECTIONS.find((section) => section.id === key)?.id ?? "frontpage";
}

export function isLegacyPath(pathname: string): boolean {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  return normalized === "/dashboard" || normalized === "/export";
}
