import type { WorkspaceSection } from "./navigation";

export const APP_BASE = "/app";

export function isPublicPath(pathname: string): boolean {
  const p = pathname.replace(/\/+$/, "") || "/";
  return p === "/" || p === "/sign-in" || p === "/register" || p === "/sign-out";
}

export function appSectionPath(id: WorkspaceSection | "diagnostics"): string {
  if (id === "frontpage") return `${APP_BASE}/brief`;
  if (id === "diagnostics") return `${APP_BASE}/diagnostics`;
  return `${APP_BASE}/${id}`;
}

export function appSectionFromPath(pathname: string): WorkspaceSection | "diagnostics" {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  if (!normalized.startsWith(APP_BASE)) return "frontpage";
  const rest = normalized.slice(APP_BASE.length) || "/";
  const key = rest.replace(/^\//, "") || "brief";
  if (key === "brief" || key === "") return "frontpage";
  if (key === "diagnostics") return "diagnostics";
  if (key === "dashboard" || key === "export") return "summary";
  return (
    (["literature", "methodology", "summary"] as const).find((s) => s === key) ?? "frontpage"
  );
}

export function isLegacyAppPath(pathname: string): boolean {
  const normalized = pathname.replace(/\/+$/, "") || "/";
  return (
    normalized === `${APP_BASE}/dashboard` ||
    normalized === `${APP_BASE}/export` ||
    normalized === "/dashboard" ||
    normalized === "/export"
  );
}
