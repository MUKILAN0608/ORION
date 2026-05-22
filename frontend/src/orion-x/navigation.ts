export type WorkspaceSection =
  | "overview"
  | "literature"
  | "methodology"
  | "analytics"
  | "outputs"
  | "activity";

/** Primary workspace destinations (Diagnostics / logs is opened from the sidebar footer). */
export const WORKSPACE_SECTIONS: Array<{ id: WorkspaceSection; label: string }> = [
  { id: "overview", label: "Research" },
  { id: "literature", label: "Literature" },
  { id: "methodology", label: "Methodology" },
  { id: "analytics", label: "Analytics" },
  { id: "outputs", label: "Outputs" },
];

export function sectionLabel(id: WorkspaceSection): string {
  if (id === "activity") return "Diagnostics";
  return WORKSPACE_SECTIONS.find((s) => s.id === id)?.label ?? id;
}
