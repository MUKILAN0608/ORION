import { sanitizeResearchText } from "./sanitizeReport";

/** Keep only substantive prose — drop headings, bullets, metadata lines. */
export function refineProse(raw: string, maxLen = 1200): string {
  let t = sanitizeResearchText(raw);
  if (!t) return "";

  const lines = t
    .split(/\n+/)
    .map((l) => l.trim())
    .filter((l) => {
      if (!l) return false;
      if (/^#{1,6}\s/.test(l)) return false;
      if (/^[-*•]\s/.test(l) && l.length < 80) return false;
      if (/^(?:\d+[\).]|section|table|figure)\b/i.test(l)) return false;
      if (/^ORION|^Mission:|^Generated:/i.test(l)) return false;
      return true;
    });

  const paras: string[] = [];
  let buf: string[] = [];
  for (const line of lines) {
    if (/^[A-Z][^.!?]{20,}[.!?]$/.test(line) || line.length > 60) {
      buf.push(line);
    } else if (buf.length) {
      paras.push(buf.join(" "));
      buf = [];
    }
  }
  if (buf.length) paras.push(buf.join(" "));

  const best = paras.sort((a, b) => b.length - a.length)[0] || lines.join(" ");
  const out = best.replace(/\s+/g, " ").trim();
  return out.length > maxLen ? `${out.slice(0, maxLen - 1)}…` : out;
}
