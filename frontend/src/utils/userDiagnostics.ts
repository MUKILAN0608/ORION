import type { OrionResult } from "../types/orion";

/** Never surface internal pipeline / governance warnings in the UI. */
const SUPPRESS_ALL_WARNINGS = true;

export type UserDiagnosticLine = {
  level: "info" | "warn" | "error";
  message: string;
};

export function buildUserDiagnostics(
  result: OrionResult | null,
  error: string | null,
  apiOk: boolean | null,
  loading: boolean
): UserDiagnosticLine[] {
  const lines: UserDiagnosticLine[] = [];

  if (error) {
    if (/quota|Storage/i.test(error)) {
      lines.push({
        level: "error",
        message:
          "Browser storage was trimmed to stay within limits. Refresh the page if a past run fails to load.",
      });
    } else if (!SUPPRESS_ALL_WARNINGS) {
      lines.push({ level: "error", message: error });
    }
  }

  if (apiOk === false) lines.push({ level: "error", message: "Research cloud is offline." });
  if (loading) lines.unshift({ level: "info", message: "Research in progress…" });
  else if (apiOk === true && !error) {
    lines.push({ level: "info", message: "Research cloud connected." });
  }

  if (result && !loading && lines.every((l) => l.level !== "error")) {
    lines.push({ level: "info", message: "Latest synthesis is available in Research and Outputs." });
  }

  if (lines.length === 0 && !loading) {
    lines.push({ level: "info", message: "No issues logged." });
  }

  return lines;
}
