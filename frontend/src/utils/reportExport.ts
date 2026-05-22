import type { LiteratureRef, OrionResult } from "../types/orion";
import { jsPDF } from "jspdf";
import { getMergedReferences, refsToTableRows } from "./refs";
import { sanitizeResearchText } from "./sanitizeReport";
import { buildEnterpriseOutputSections } from "./extractOutputSections";
import { buildResearchBrief } from "./researchBrief";

export type ReportSectionKey =
  | "executive_summary"
  | "structured_synthesis"
  | "research_proposal_markdown"
  | "formatted_report"
  | "final_report"
  | "integrity_report"
  | "hallucination_report"
  | "publication_readiness"
  | "novelty_validation"
  | "hypotheses"
  | "graph_intelligence";

export const REPORT_SECTIONS: Array<{ title: string; key: ReportSectionKey }> = [
  { title: "Executive summary", key: "executive_summary" },
  { title: "Literature synthesis", key: "structured_synthesis" },
  { title: "Methodology", key: "research_proposal_markdown" },
  { title: "Full report", key: "formatted_report" },
  { title: "Final report", key: "final_report" },
  { title: "Integrity validation", key: "integrity_report" },
  { title: "Hallucination scan", key: "hallucination_report" },
  { title: "Publication readiness", key: "publication_readiness" },
];

function sectionText(result: OrionResult | null, key: ReportSectionKey): string {
  if (!result) return "";
  const raw = result[key];
  if (typeof raw === "string" && raw.trim()) return sanitizeResearchText(raw.trim());
  if (key === "formatted_report") {
    const alt = result.final_report;
    return typeof alt === "string" ? sanitizeResearchText(alt.trim()) : "";
  }
  return "";
}

function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 48) || "report";
}

export function downloadBlob(filename: string, content: string, mime = "text/plain;charset=utf-8") {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.style.display = "none";
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export function exportSectionMarkdown(
  result: OrionResult,
  sectionKey: ReportSectionKey,
  topic: string
): void {
  const section = REPORT_SECTIONS.find((s) => s.key === sectionKey);
  const title = section?.title ?? sectionKey;
  const body = sectionText(result, sectionKey);
  if (!body) return;
  const md = `# ${title}\n\n**Research:** ${topic}\n\n**Generated:** ${new Date().toISOString()}\n\n---\n\n${body}\n`;
  downloadBlob(
    `orion-${slugify(topic)}-${sectionKey}.md`,
    md,
    "text/markdown;charset=utf-8"
  );
}

export function buildEnterpriseReportMarkdown(
  result: OrionResult,
  topic: string,
  refs: LiteratureRef[] = getMergedReferences(result)
): string {
  const lines: string[] = [];
  const stamp = new Date().toISOString();
  const brief = buildResearchBrief(result, topic);

  lines.push("# ORION X — Research Report");
  lines.push("");
  lines.push(`**Topic:** ${topic || result.mission || "Untitled research"}`);
  lines.push(`**Generated:** ${stamp}`);
  lines.push("");

  if (brief.problemStatement) {
    lines.push("## Problem statement");
    lines.push("");
    lines.push(brief.problemStatement);
    lines.push("");
  }
  if (brief.researchGap) {
    lines.push("## Research gap");
    lines.push("");
    lines.push(brief.researchGap);
    lines.push("");
  }
  if (brief.noveltyNote) {
    lines.push("## Novelty");
    lines.push("");
    lines.push(brief.noveltyNote);
    lines.push("");
  }

  for (const section of buildEnterpriseOutputSections(result)) {
    lines.push(`## ${section.title}`);
    lines.push("");
    lines.push(section.body);
    lines.push("");
  }

  if (refs.length) {
    lines.push("## Literature corpus (excerpt)");
    lines.push("");
    const rows = refsToTableRows(refs, topic);
    lines.push("| # | Year | Title | Cluster | Relevance |");
    lines.push("| --- | --- | --- | --- | --- |");
    rows.slice(0, 80).forEach((r, i) => {
      const title = r.title.replace(/\|/g, "\\|");
      lines.push(`| ${i + 1} | ${r.year} | ${title} | ${r.cluster} | ${r.relevanceScore.toFixed(2)} |`);
    });
    lines.push("");
  }

  lines.push("---");
  lines.push("");
  lines.push("*ORION X Scientific Intelligence Cloud*");
  return lines.join("\n");
}

export function buildFullReportMarkdown(
  result: OrionResult,
  topic: string,
  refs: LiteratureRef[] = getMergedReferences(result)
): string {
  const enterprise = buildEnterpriseReportMarkdown(result, topic, refs);
  if (buildEnterpriseOutputSections(result).length > 0) return enterprise;

  const lines: string[] = [];
  const stamp = new Date().toISOString();

  lines.push("# ORION X — Autonomous Research Report");
  lines.push("");
  lines.push(`**Mission:** ${topic || result.mission || "Untitled research"}`);
  lines.push(`**Generated:** ${stamp}`);
  if (result.routed_domain_agents?.length) {
    lines.push(`**Domain agents:** ${result.routed_domain_agents.join(", ")}`);
  }
  lines.push("");
  lines.push("---");
  lines.push("");

  for (const { title, key } of REPORT_SECTIONS) {
    const body = sectionText(result, key);
    if (!body) continue;
    lines.push(`## ${title}`);
    lines.push("");
    lines.push(body);
    lines.push("");
  }

  if (result.semantic_consistency_signal) {
    lines.push("## Semantic consistency");
    lines.push("");
    lines.push(String(result.semantic_consistency_signal).trim());
    lines.push("");
  }

  const collapse = result.semantic_collapse as Record<string, unknown> | undefined;
  if (collapse && typeof collapse === "object") {
    lines.push("## Ontology routing stabilization");
    lines.push("");
    lines.push(
      [
        `- Collapsed ontology: ${collapse.collapsed_ontology ?? "—"}`,
        `- Locked registry: ${collapse.locked_registry_key ?? "—"}`,
        `- Collapse confidence: ${collapse.collapse_confidence ?? collapse.synthesis_confidence ?? "—"}`,
        `- Semantic instability: ${collapse.semantic_instability ?? "—"}`,
        `- Survivors: ${collapse.survivor_count ?? "—"}`,
        `- Suppressed (contamination): ${collapse.suppressed_count ?? "—"}`,
      ].join("\n")
    );
    lines.push("");
    lines.push("Priority order: mission ontology > benchmark lineage > modality lineage > deployment > methodology > semantic similarity");
    lines.push("");
  }

  if (result.graph_intelligence && typeof result.graph_intelligence === "string") {
    lines.push("## Graph intelligence");
    lines.push("");
    lines.push(result.graph_intelligence.trim());
    lines.push("");
  }

  if (refs.length) {
    lines.push("## Literature references");
    lines.push("");
    const rows = refsToTableRows(refs);
    lines.push("| Title | Year | Citations | Relevance | Methodology |");
    lines.push("| --- | --- | --- | --- | --- |");
    for (const r of rows) {
      const title = r.title.replace(/\|/g, "\\|");
      const method = (r.methodology || "—").replace(/\|/g, "\\|").slice(0, 120);
      lines.push(
        `| ${title} | ${r.year} | ${r.citations} | ${r.relevanceScore.toFixed(2)} | ${method} |`
      );
    }
    lines.push("");
  }

  const warnings = result.research_pipeline_warnings;
  if (warnings?.length) {
    lines.push("## Pipeline warnings");
    lines.push("");
    for (const w of warnings) lines.push(`- ${w}`);
    lines.push("");
  }

  const wf = (result as { distributed?: { workflow_id?: string } }).distributed?.workflow_id;
  if (wf) {
    lines.push("## Workflow");
    lines.push("");
    lines.push(`- Workflow ID: \`${wf}\``);
    lines.push("");
  }

  lines.push("---");
  lines.push("");
  lines.push("*Report generated by ORION X Scientific Intelligence Cloud.*");
  return lines.join("\n");
}

export function downloadFullReport(
  result: OrionResult,
  topic: string,
  refs?: LiteratureRef[]
) {
  const md = buildFullReportMarkdown(result, topic, refs ?? getMergedReferences(result));
  downloadBlob(
    `orion-report-${slugify(topic)}-${Date.now()}.md`,
    md,
    "text/markdown;charset=utf-8"
  );
}

export function downloadFullReportJson(result: OrionResult, topic: string) {
  const payload = {
    exported_at: new Date().toISOString(),
    topic,
    result,
  };
  downloadBlob(
    `orion-report-${slugify(topic)}-${Date.now()}.json`,
    JSON.stringify(payload, null, 2),
    "application/json;charset=utf-8"
  );
}

function stripMarkdownForPdf(md: string): string {
  return md
    .replace(/\r\n/g, "\n")
    .replace(/^#+\s+/gm, "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*([^*]+)\*/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
}

/**
 * Client-side PDF suitable for archival / sharing. Very long reports are truncated with a notice.
 */
export function downloadFullReportPdf(
  result: OrionResult,
  topic: string,
  refs?: LiteratureRef[]
) {
  const merged = refs ?? getMergedReferences(result);
  const md = buildEnterpriseReportMarkdown(result, topic, merged);
  const plain = stripMarkdownForPdf(md);

  const doc = new jsPDF({ unit: "pt", format: "a4" });
  const margin = 48;
  const pageH = doc.internal.pageSize.getHeight();
  const pageW = doc.internal.pageSize.getWidth();
  const maxW = pageW - margin * 2;
  let y = margin;
  const lineBody = 11;
  const lineGap = 4;

  const needSpace = (h: number) => {
    if (y + h > pageH - margin) {
      doc.addPage();
      y = margin;
    }
  };

  doc.setFont("helvetica", "bold");
  doc.setFontSize(16);
  needSpace(22);
  doc.text("ORION X — Enterprise Research Report", margin, y);
  y += 22;

  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);
  const metaLines = doc.splitTextToSize(
    `Mission: ${topic || result.mission || "—"}\nGenerated: ${new Date().toISOString()}`,
    maxW
  );
  for (const line of metaLines) {
    needSpace(lineBody);
    doc.text(line, margin, y);
    y += lineBody;
  }
  y += lineGap * 2;

  doc.setFont("helvetica", "normal");
  doc.setFontSize(10);

  const maxContentLines = 900;
  let count = 0;
  const paragraphs = plain.split(/\n{2,}/);
  outer: for (const para of paragraphs) {
    const wrapped = doc.splitTextToSize(para.trim(), maxW);
    for (const line of wrapped) {
      if (count++ > maxContentLines) break outer;
      needSpace(lineBody * 1.2);
      doc.text(line, margin, y);
      y += lineBody * 1.18;
    }
    y += lineGap;
  }

  if (count > maxContentLines) {
    needSpace(lineBody * 2);
    doc.setFont("helvetica", "italic");
    doc.setFontSize(9);
    doc.text(
      "… Body truncated for PDF size. Re-run with a narrower scope for a shorter report.",
      margin,
      y
    );
    y += lineBody * 2;
    doc.setFont("helvetica", "normal");
  }

  doc.setFont("helvetica", "bold");
  doc.setFontSize(11);
  needSpace(20);
  doc.text("References (excerpt)", margin, y);
  y += 16;
  doc.setFont("helvetica", "normal");
  doc.setFontSize(9);
  let refLines = 0;
  for (const row of refsToTableRows(merged).slice(0, 100)) {
    if (refLines++ > 120) break;
    const block = `${row.year} · ${row.title}`;
    for (const line of doc.splitTextToSize(block, maxW)) {
      needSpace(11);
      doc.text(line, margin, y);
      y += 11;
    }
  }

  doc.save(`orion-report-${slugify(topic)}-${Date.now()}.pdf`);
}

export function getSectionPreview(result: OrionResult | null, key: ReportSectionKey, max = 400): string {
  const text = sectionText(result, key);
  if (!text) return "";
  return text.length > max ? `${text.slice(0, max)}…` : text;
}
