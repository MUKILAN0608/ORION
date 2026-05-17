export function splitH2Sections(markdown: string): { title: string; body: string }[] {
  const text = markdown || "";
  if (!text.trim()) return [];
  const parts = text.split(/\n(?=## [^#])/);
  const out: { title: string; body: string }[] = [];
  for (const block of parts) {
    const trimmed = block.trim();
    if (!trimmed) continue;
    const lines = trimmed.split("\n");
    if (lines[0]?.startsWith("## ")) {
      out.push({ title: lines[0].slice(3).trim(), body: lines.slice(1).join("\n").trim() });
    } else {
      out.push({ title: "Preamble", body: trimmed });
    }
  }
  return out;
}

export function literatureTrendData(litIntel: Record<string, unknown> | undefined): { year: string; count: number }[] {
  const rows = litIntel?.year_trend_counts;
  if (Array.isArray(rows)) {
    return rows.map((r) => ({
      year: String((r as { year?: string }).year ?? ""),
      count: Number((r as { count?: number }).count ?? 0),
    }));
  }
  return [];
}
