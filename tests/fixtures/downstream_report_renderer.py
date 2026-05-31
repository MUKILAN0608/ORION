"""Build on-screen ORION report sections (mirrors frontend extractOutputSections 1–11)."""

from __future__ import annotations

import asyncio
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from orion_publication_adapter import build_legacy_compatible_payload
from research_contracts import build_publication_contracts

from tests.fixtures.downstream_domain_payloads import DOMAINS, get_domain_payload

REPORT_OUTPUT_DIR = Path(__file__).resolve().parents[1] / "output" / "reports"
LIVE_REPORT_OUTPUT_DIR = REPORT_OUTPUT_DIR / "orion_live"


def build_refined_result(domain: str) -> Dict[str, Any]:
    raw = get_domain_payload(domain)
    contracts = build_publication_contracts(raw)
    return build_legacy_compatible_payload({**raw, **contracts})


def build_ui_sections(result: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Return (title, body) pairs matching the enterprise 11-section report UI."""
    topic = str(result.get("topic") or "Research mission")
    domain = result.get("domain_intelligence") or {}
    problem_lock = result.get("problem_statement_lock") or {}
    overview = result.get("overview_contract") or {}
    output_summary = result.get("output_summary_contract") or {}

    def _s(val: Any, limit: int = 12000) -> str:
        return str(val or "").strip()[:limit]

    # 1. Research Identity
    identity_lines = [f"**Title:** {topic}"]
    if domain.get("primary_domain"):
        identity_lines.append(f"**Primary domain:** {domain['primary_domain']}")
    if domain.get("secondary_domain"):
        identity_lines.append(f"**Secondary domain:** {domain['secondary_domain']}")
    if domain.get("subdomain"):
        identity_lines.append(f"**Subdomain:** {domain['subdomain']}")
    if domain.get("application_domain"):
        identity_lines.append(f"**Application domain:** {domain['application_domain']}")

    sections: List[Tuple[str, str]] = [
        ("1. Research Identity", "\n\n".join(identity_lines)),
        (
            "2. Problem Definition",
            _s(problem_lock.get("statement") or overview.get("problem_statement")),
        ),
        ("3. Research Gap", _s(result.get("gap_dossier") or (result.get("research_gap_contract") or {}).get("summary"), 10000)),
        ("4. Scientific Contribution & Novelty", _s(result.get("novelty") or result.get("novelty_validation"), 8000)),
        ("5. Literature Review & Key Findings", _s(result.get("literature_review_narrative"), 10000)),
        ("6. Methodology & Technical Architecture", _s(result.get("plan"), 8000)),
        ("7. Benchmark Governance", _s(result.get("dataset_benchmark_narrative"), 3000)),
        ("8. Stress Testing", _s(result.get("stress_testing_narrative"), 2500)),
        ("9. Deployment Realism", _s(result.get("deployment_realism_narrative"), 3000)),
        (
            "10. Risk Governance",
            _s(
                result.get("operational_risk_narrative")
                or result.get("failure_diagnostics"),
                3000,
            ),
        ),
        ("11. Reproducibility", _s(result.get("reproducibility_narrative"), 2500)),
        (
            "12. Scientific Verdict",
            _s(output_summary.get("conclusion_summary") or result.get("executive_summary"), 4000),
        ),
        ("13. References", _s(result.get("references_section"), 12000)),
    ]
    return [(title, body) for title, body in sections if body.strip()]


def format_terminal_report(domain: str, sections: List[Tuple[str, str]]) -> str:
    width = 88
    lines = [
        "",
        "=" * width,
        f" ORION X — DOWNSTREAM REPORT PREVIEW ({domain.upper()}) ",
        "=" * width,
        "",
    ]
    for title, body in sections:
        lines.append("-" * width)
        lines.append(title.upper())
        lines.append("-" * width)
        lines.append(body)
        lines.append("")
    lines.append("=" * width)
    lines.append(f" End of report ({len(sections)} sections with content) ")
    lines.append("=" * width)
    lines.append("")
    return "\n".join(lines)


def _markdown_to_html(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = escaped.replace("\n\n", "</p><p>")
    escaped = escaped.replace("\n", "<br>\n")
    return f"<p>{escaped}</p>"


def render_html_report(domain: str, sections: List[Tuple[str, str]], *, topic: str) -> str:
    section_html = []
    nav_links = []
    for idx, (title, body) in enumerate(sections):
        sid = f"section-{idx}"
        nav_links.append(f'<a href="#{sid}">{html.escape(title)}</a>')
        section_html.append(
            f'<section id="{sid}" class="report-section">'
            f"<h2>{html.escape(title)}</h2>"
            f'<div class="body">{_markdown_to_html(body)}</div>'
            f"</section>"
        )
    domain_label = domain.replace("_", " ").title()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>ORION X Report — {html.escape(domain_label)}</title>
  <style>
    :root {{
      --bg: #0f1419;
      --panel: #1a2332;
      --text: #e8ecf1;
      --muted: #8b9cb3;
      --accent: #3d8bfd;
      --border: #2d3a4f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }}
    header {{
      position: sticky;
      top: 0;
      z-index: 10;
      background: rgba(15, 20, 25, 0.95);
      border-bottom: 1px solid var(--border);
      padding: 1rem 1.5rem;
    }}
    header h1 {{ margin: 0 0 0.35rem; font-size: 1.25rem; }}
    header p {{ margin: 0; color: var(--muted); font-size: 0.9rem; }}
    nav {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem 1rem;
      margin-top: 0.75rem;
      font-size: 0.85rem;
    }}
    nav a {{ color: var(--accent); text-decoration: none; }}
    nav a:hover {{ text-decoration: underline; }}
    main {{ max-width: 52rem; margin: 0 auto; padding: 1.5rem; }}
    .report-section {{
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 1.25rem 1.5rem;
      margin-bottom: 1.25rem;
    }}
    .report-section h2 {{
      margin: 0 0 1rem;
      font-size: 1.05rem;
      color: var(--accent);
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.5rem;
    }}
    .body p {{ margin: 0 0 0.75rem; }}
    footer {{
      text-align: center;
      color: var(--muted);
      font-size: 0.8rem;
      padding: 2rem 1rem 3rem;
    }}
  </style>
</head>
<body>
  <header>
    <h1>ORION X — Publication Report Preview</h1>
    <p>{html.escape(topic)}</p>
    <p>Source: <strong>{html.escape(domain_label)}</strong> · ORION vNext live pipeline + downstream refinement</p>
    <nav>{"".join(nav_links)}</nav>
  </header>
  <main>
    {"".join(section_html)}
  </main>
  <footer>Generated by scripts/render_downstream_report.py — not live pipeline output</footer>
</body>
</html>"""


def write_domain_report(
    domain: str,
    *,
    output_dir: Path | None = None,
    print_terminal: bool = True,
) -> Path:
    result = build_refined_result(domain)
    sections = build_ui_sections(result)
    out_dir = output_dir or REPORT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = out_dir / f"{domain}_report.html"
    md_path = out_dir / f"{domain}_report.md"

    html_path.write_text(
        render_html_report(domain, sections, topic=str(result.get("topic") or "")),
        encoding="utf-8",
    )

    md_lines = [f"# {result.get('topic', domain)}\n"]
    for title, body in sections:
        md_lines.append(f"\n## {title}\n\n{body}\n")
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    if print_terminal:
        print(format_terminal_report(domain, sections))
        print(f"HTML report: {html_path}")
        print(f"Markdown:    {md_path}")

    return html_path


def render_all_domains(*, output_dir: Path | None = None, print_terminal: bool = False) -> List[Path]:
    paths = []
    for domain in DOMAINS:
        paths.append(write_domain_report(domain, output_dir=output_dir, print_terminal=print_terminal))
    return paths


def domain_run_params(domain: str) -> Dict[str, Any]:
    """Topic/constraints/goals for a live vNext run (no synthetic refs or gap text)."""
    payload = get_domain_payload(domain)
    family = str((payload.get("domain_intelligence") or {}).get("canonical_family") or "")
    selected = [family] if family else []
    return {
        "topic": str(payload.get("topic") or ""),
        "constraints": str(payload.get("constraints") or ""),
        "goals": str(payload.get("goals") or ""),
        "selected_domains": selected,
    }


def _json_safe(result: Dict[str, Any]) -> Dict[str, Any]:
    return json.loads(json.dumps(result, default=str))


def save_orion_result_json(result: Dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_safe(result), indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_orion_result_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_report_from_orion_result(
    result: Dict[str, Any],
    slug: str,
    *,
    output_dir: Path | None = None,
    print_terminal: bool = True,
) -> Tuple[Path, Path]:
    """Render UI sections from a real run_orion_vnext() payload (already legacy-adapted)."""
    sections = build_ui_sections(result)
    out_dir = output_dir or LIVE_REPORT_OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = out_dir / f"{slug}_report.html"
    md_path = out_dir / f"{slug}_report.md"
    topic = str(result.get("topic") or slug)

    html_path.write_text(render_html_report(slug, sections, topic=topic), encoding="utf-8")
    md_lines = [f"# {topic}\n", f"_Source: ORION vNext live pipeline_\n"]
    for title, body in sections:
        md_lines.append(f"\n## {title}\n\n{body}\n")
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    if print_terminal:
        print(format_terminal_report(slug, sections))
        print(f"HTML report: {html_path}")
        print(f"Markdown:    {md_path}")

    return html_path, md_path


def finalize_live_orion_result(
    result: Dict[str, Any],
    *,
    seed_family: str = "",
    skip_literature_recovery: bool = False,
) -> Dict[str, Any]:
    """
    After a live vNext run: correct mis-routed domain labels and rebuild publication contracts.
    """
    topic = str(result.get("topic") or "")
    if seed_family:
        from config.orion_x_domain_intelligence import resolve_domain_intelligence

        corrected = resolve_domain_intelligence(topic, seed_family=seed_family)
        result = {**result, "domain_intelligence": corrected}
        lock = dict(result.get("ontology_lock") or {})
        if lock:
            lock["registry_key"] = seed_family
            lock["domain_intelligence"] = corrected
            result["ontology_lock"] = lock

    from orion_literature_recovery import apply_literature_recovery_to_result

    if not skip_literature_recovery:
        result = apply_literature_recovery_to_result(result, seed_family=seed_family)

    contracts = build_publication_contracts(result)
    merged = {**result, **contracts}
    return build_legacy_compatible_payload(merged)


async def run_orion_live_and_render(
    *,
    topic: str,
    slug: str,
    constraints: str = "",
    goals: str = "",
    selected_domains: Optional[List[str]] = None,
    user_id: str = "live-report-preview",
    strict_domain_lock: bool = True,
    agent_mode: str = "hybrid",
    output_dir: Path | None = None,
    print_terminal: bool = True,
    save_json: bool = True,
) -> Dict[str, Any]:
    """
    Run the real ORION vNext pipeline and render the on-screen report from its output.
    Requires GEMINI_API_KEY (and normal ORION .env) — same as production/API runs.
    """
    from orion_vnext_system import run_orion_vnext

    print(f"[ORION] Starting vNext pipeline for: {topic[:100]}...", flush=True)
    started = datetime.now(timezone.utc)

    result = await run_orion_vnext(
        topic=topic.strip(),
        user_id=user_id,
        strict_domain_lock=strict_domain_lock,
        agent_mode=agent_mode,
        selected_domains=list(selected_domains or []),
        constraints=constraints.strip(),
        goals=goals.strip(),
    )

    seed_family = ""
    if selected_domains:
        seed_family = str(selected_domains[0] or "").strip()
    result = finalize_live_orion_result(result, seed_family=seed_family)

    elapsed = (datetime.now(timezone.utc) - started).total_seconds()
    warnings = list(result.get("research_pipeline_warnings") or [])
    print(f"[ORION] Pipeline finished in {elapsed:.0f}s. warnings={len(warnings)}", flush=True)

    out_dir = output_dir or LIVE_REPORT_OUTPUT_DIR
    if save_json:
        ts = started.strftime("%Y%m%d_%H%M%S")
        json_path = out_dir / f"{slug}_{ts}.json"
        save_orion_result_json(result, json_path)
        latest = out_dir / f"{slug}_latest.json"
        save_orion_result_json(result, latest)
        print(f"[ORION] Saved JSON: {json_path}", flush=True)
        print(f"[ORION] Latest JSON: {latest}", flush=True)

    write_report_from_orion_result(
        result,
        slug,
        output_dir=out_dir,
        print_terminal=print_terminal,
    )
    return result


def run_orion_live_sync(**kwargs: Any) -> Dict[str, Any]:
    return asyncio.run(run_orion_live_and_render(**kwargs))
