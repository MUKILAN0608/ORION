import type { LiteratureRef } from "../types/orion";

const STOP = new Set(
  "a an the and or for of in on at to with by from as is are was were be been being this that these those it its".split(
    " "
  )
);

export function topicTokens(topic: string): Set<string> {
  const words = topic
    .toLowerCase()
    .replace(/[^a-z0-9\s-]/g, " ")
    .split(/\s+/)
    .filter((w) => w.length > 2 && !STOP.has(w));
  return new Set(words);
}

function refTokens(ref: LiteratureRef): Set<string> {
  const blob = `${ref.title || ""} ${ref.methodology || ""} ${ref.methodology_family || ""}`.toLowerCase();
  const words = blob.replace(/[^a-z0-9\s-]/g, " ").split(/\s+/).filter((w) => w.length > 2);
  return new Set(words);
}

export function refTopicAlignment(ref: LiteratureRef, topic: string): number {
  const tw = topicTokens(topic);
  if (!tw.size) return 1;
  const rw = refTokens(ref);
  if (!rw.size) return 0;
  let hit = 0;
  for (const w of tw) if (rw.has(w)) hit++;
  const overlap = hit / tw.size;
  const rel = Number(ref.relevance_score ?? 0);
  const domain = String(ref.domain_alignment || "").toLowerCase();
  const domainBoost = domain === "low" ? -0.25 : domain === "high" ? 0.1 : 0;
  return Math.min(1, Math.max(0, overlap * 0.65 + rel * 0.35 + domainBoost));
}

/** Drop cross-domain and weakly aligned papers for literature views. */
export function filterRefsByTopic(
  refs: LiteratureRef[],
  topic: string,
  minAlignment = 0.22
): LiteratureRef[] {
  const t = topic.trim();
  if (!t || refs.length === 0) return refs;
  return refs
    .filter((r) => refTopicAlignment(r, t) >= minAlignment)
    .sort((a, b) => Number(b.relevance_score ?? 0) - Number(a.relevance_score ?? 0));
}
