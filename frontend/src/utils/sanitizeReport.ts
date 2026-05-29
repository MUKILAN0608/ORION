/** Strip internal governance / domain-lock boilerplate from user-facing report text. */
const DROP_LINE =
  /domain\s*lock|strict\s*domain|ontology\s*lock|mission\s*lock|domain-based\s*focus|mission\s*integrity|ORION_GATE|governance|saas_|hgfc_|trust_gate|validator_authority|governance_replan|execution_gate_halt|forecast_vocabulary|forecast_template|vstrict|firewall|degraded\s*gracefully|validator-first|universal\s*core|hallucination_prevention|stripped\s+\d+\s+incompatible|critical failures remain|envelope|replan:/i;

const DROP_PARAGRAPH =
  /^(?:\s*[-*•]\s*)?(?:domain|ontology|mission|validator|governance|execution_gate)/i;

const INTERNAL_SIGNAL =
  /governance|suppression|rollback|middleware|orchestration|validator|execution[_\s-]*gate|synthesis[_\s-]*blocked|pipeline[_\s-]*power|hard[_\s-]*fail|vstrict|firewall|halted/i;

export function sanitizeResearchText(text: string): string {
  if (!text.trim()) return "";
  const lines = text.split("\n");
  const kept = lines.filter((line) => {
    const t = line.trim();
    if (!t) return true;
    if (DROP_LINE.test(t)) return false;
    if (DROP_PARAGRAPH.test(t)) return false;
    return true;
  });
  let out = kept.join("\n");
  out = out.replace(/\n{3,}/g, "\n\n");
  return out.trim();
}

export function sanitizeInternalSignal(text: string): string {
  const clean = sanitizeResearchText(text || "");
  if (!clean) return "";
  if (INTERNAL_SIGNAL.test(clean)) return "";
  return clean.trim();
}
