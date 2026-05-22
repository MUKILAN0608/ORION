/**
 * Split free text into constraint sentences (lightweight, no NLP deps).
 */
export function sentenceTokenize(text: string): string[] {
  const raw = text.trim();
  if (!raw) return [];
  const parts = raw
    .split(/(?<=[.!?])\s+|\n+/)
    .map((s) => s.replace(/^[\s\-•*]+/, "").trim())
    .filter((s) => s.length >= 8);
  if (parts.length > 0) return parts;
  return raw.length >= 8 ? [raw] : [];
}

export function mergeUniqueConstraints(existing: string[], incoming: string[]): string[] {
  const seen = new Set(existing.map((c) => c.toLowerCase()));
  const out = [...existing];
  for (const s of incoming) {
    const k = s.toLowerCase();
    if (!seen.has(k)) {
      seen.add(k);
      out.push(s);
    }
  }
  return out;
}
