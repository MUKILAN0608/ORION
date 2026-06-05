#!/usr/bin/env python3
"""Build ORION architecture SVGs: compact landscape (default) + full portrait."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "architecture"

C = {
    "ink": "#000000",
    "ink2": "#1A1A18",
    "body": "#000000",
    "flow": "#4A4A46",
    "neutral_bg": "#F1EFE8",
    "neutral_stroke": "#5F5E5A",
    "gov_bg": "#EEEDFE",
    "gov_stroke": "#534AB7",
    "gov_text": "#534AB7",
    "gov_title": "#3C3489",
    "green_bg": "#E1F5EE",
    "green_stroke": "#0F6E56",
    "green_text": "#0F6E56",
    "green_title": "#085041",
    "blue_bg": "#E6F1FB",
    "blue_stroke": "#185FA5",
    "blue_text": "#185FA5",
    "blue_title": "#0C447C",
    "mem_bg": "#FAECE7",
    "mem_stroke": "#993C1D",
    "mem_text": "#993C1D",
    "mem_title": "#712B19",
    "amber_bg": "#FAEEDA",
    "amber_stroke": "#854F0B",
    "amber_text": "#854F0B",
    "amber_title": "#633806",
    "trust_bg": "#EAF3DE",
    "trust_stroke": "#3B6D11",
    "trust_text": "#3B6D11",
    "trust_title": "#27500A",
}

STYLES = """<defs>
  <filter id="shadow" x="-6%" y="-10%" width="112%" height="120%">
    <feDropShadow dx="0" dy="3" stdDeviation="5" flood-color="#141413" flood-opacity="0.06"/>
  </filter>
  <style type="text/css"><![CDATA[
    text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;text-rendering:geometricPrecision;font-weight:700}
    .band-lbl{font-size:17px;font-weight:800;fill:#000000;letter-spacing:0.08em;text-transform:uppercase}
    .layer-title{font-size:22px;font-weight:800}
    .layer-sub{font-size:17px;font-weight:700}
    .bullets{font-size:16px;font-weight:700;fill:#000000}
    .banner-txt{font-size:17px;font-weight:800;fill:#000000}
    .flow-lbl{font-size:16px;font-weight:800;fill:#000000}
    .swarm-title{font-size:17px;font-weight:800}
    .swarm-sub{font-size:16px;font-weight:700}
    .row-pill{font-size:15px;font-weight:800;letter-spacing:0.04em}
    .infra-line{font-size:16px;font-weight:700;fill:#000000}
    .io-title{font-size:20px;font-weight:800;fill:#000000}
    .io-sub{font-size:17px;font-weight:700;fill:#1A1A18}
    .cell-txt{font-size:15px;font-weight:700}
    .side-lbl{font-size:16px;font-weight:800;fill:#000000}
  ]]></style>
  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
    <path d="M2 1L8 5L2 9" fill="none" stroke="#5F5E5A" stroke-width="2" stroke-linecap="round"/>
  </marker>
  <marker id="arrow-sm" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M2 1L8 5L2 9" fill="none" stroke="#5F5E5A" stroke-width="1.6" stroke-linecap="round"/>
  </marker>
</defs>"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;")


def svg_open(out: list[str], w: int, h: int, label: str) -> None:
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="auto" '
        f'preserveAspectRatio="xMidYMid meet" role="img" aria-label="{esc(label)}">'
    )
    out.append(f"<title>{esc(label)}</title>")
    out.append(STYLES)
    out.append(f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>')


def write(path: Path, lines: list[str], w: int, h: int) -> None:
    path.write_text("\n".join(lines + ["</svg>"]), encoding="utf-8")
    print(f"Wrote {path} ({len(lines)} elements, {w}×{h})")


# ─── Landscape (computed layout — no overlaps) ───────────────────────────────

def build_landscape() -> tuple[list[str], int, int]:
    W = 1920
    M = 48
    GAP = 28
    ZONE_PAD = 20
    BAND_GAP = 36
    FLOW_GAP = 32
    out: list[str] = []

    def add(*lines: str) -> None:
        out.extend(lines)

    inner_w = W - 2 * M

    def card_h(bullets: list[str]) -> int:
        return 118 + len(bullets) * 28

    def band_label(y: int, text: str) -> None:
        add(f'<text x="{M}" y="{y}" class="band-lbl">{esc(text)}</text>')

    def zone(y: int, h: int, fill: str) -> None:
        add(f'<rect x="{M}" y="{y}" width="{inner_w}" height="{h}" rx="14" fill="{fill}"/>')

    def h_flow(x1: int, x2: int, y: int) -> None:
        add(f'<line x1="{x1 + 6}" y1="{y}" x2="{x2 - 6}" y2="{y}" stroke="{C["flow"]}" stroke-width="2.5" opacity="0.9" marker-end="url(#arrow)"/>')

    def v_flow(x: int, y1: int, y2: int, label: str = "") -> None:
        mid = (y1 + y2) // 2
        add(f'<line x1="{x}" y1="{y1 + 4}" x2="{x}" y2="{y2 - 4}" stroke="{C["flow"]}" stroke-width="2.5" opacity="0.9" marker-end="url(#arrow)"/>')
        if label:
            add(f'<text x="{x}" y="{mid + 5}" text-anchor="middle" class="flow-lbl">{esc(label)}</text>')

    def card(
        x: int, y: int, w: int, h: int,
        title: str, sub: str, bullets: list[str],
        bg: str, stroke: str, tf: str, sf: str, _bf: str,
    ) -> None:
        add("<g filter=\"url(#shadow)\">")
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{bg}" stroke="{stroke}" stroke-width="1.6"/>')
        add(f'<rect x="{x}" y="{y + 14}" width="5" height="{h - 28}" rx="2" fill="{stroke}" opacity="0.9"/>')
        cx = x + w // 2
        add(f'<text x="{cx}" y="{y + 38}" text-anchor="middle" class="layer-title" fill="{tf}">{esc(title)}</text>')
        add(f'<text x="{cx}" y="{y + 64}" text-anchor="middle" class="layer-sub" fill="{sf}">{esc(sub)}</text>')
        by = y + 92
        for line in bullets:
            add(f'<text x="{cx}" y="{by}" text-anchor="middle" class="bullets">{esc(line)}</text>')
            by += 28
        add("</g>")

    def swarm_tile(x: int, y: int, w: int, h: int, name: str, bg: str, stroke: str) -> None:
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>')
        add(f'<text x="{x + w // 2}" y="{y + h // 2}" text-anchor="middle" dominant-baseline="central" class="swarm-title" fill="{C["ink"]}">{esc(name)}</text>')

    def row_pill(x: int, y: int, w: int, label: str, stroke: str) -> None:
        add(f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.5"/>')
        add(f'<text x="{x + w // 2}" y="{y + 18}" text-anchor="middle" class="row-pill" fill="{stroke}">{esc(label)}</text>')

    row_a = [
        ("Research problem", "Mission ingestion point", ["Scientific topic + constraints"], C["neutral_bg"], C["neutral_stroke"], C["ink"], C["ink2"], C["ink2"]),
        ("Mission governance", "Validator-first control plane", ["18-phase execution ledger", "Ontology lock · domain registry", "Contamination firewall"], C["gov_bg"], C["gov_stroke"], C["gov_title"], C["gov_text"], C["gov_text"]),
        ("Knowledge acquisition", "Distributed literature ingest", ["OpenAlex · Semantic Scholar · arXiv", "CORE · Springer · repositories", "Evidence graph construction"], C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"], C["green_text"]),
        ("Literature intelligence", "Ontology-native deep analysis", ["Methodology & benchmark extraction", "Experimental design analysis", "Research ecosystem modelling"], C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"], C["green_text"]),
    ]
    row_b = [
        ("QIPSR", "Probabilistic semantic reasoning", ["Quantum-inspired semantic encoding", "Uncertainty-aware inference · clustering"], C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"], C["blue_text"]),
        ("HGFC", "Graph-centric federated cognition", ["Knowledge graph · citation traversal", "Topology reasoning · novelty graphs"], C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"], C["blue_text"]),
        ("Federated memory", "Scientific memory ecosystem", ["Episodic · semantic · working memory", "Shared memory · lineage · novelty registry"], C["mem_bg"], C["mem_stroke"], C["mem_title"], C["mem_text"], C["mem_text"]),
    ]
    out_row = [
        ("Gap & novelty", "Research opportunity intelligence", ["Gap dossiers · novelty assessment", "Contribution & ranking"], C["amber_bg"], C["amber_stroke"], C["amber_title"], C["amber_text"], C["amber_text"]),
        ("Discovery & design", "Autonomous methodology design", ["Methodology blueprint", "Benchmark & evaluation strategy"], C["amber_bg"], C["amber_stroke"], C["amber_title"], C["amber_text"], C["amber_text"]),
        ("Trust & validation", "Scientific integrity framework", ["Integrity · evidence consistency", "Reproducibility · audit trail"], C["trust_bg"], C["trust_stroke"], C["trust_title"], C["trust_text"], C["trust_text"]),
        ("Report synthesis", "Publication-grade assembly", ["Research identity · gap analysis", "Risk governance · scientific verdict"], C["gov_bg"], C["gov_stroke"], C["gov_title"], C["gov_text"], C["gov_text"]),
        ("Scientific output", "Evidence-grounded deliverable", ["Validated · reproducible report", "Peer-review simulation ready"], C["neutral_bg"], C["neutral_stroke"], C["ink"], C["ink2"], C["ink2"]),
    ]
    swarm_rows = [
        ("Coordination layer", C["green_stroke"], C["green_bg"], [
            "Literature intelligence", "Scientific gap swarm", "Benchmark swarm", "Novelty swarm",
        ]),
        ("Methodology layer", C["blue_stroke"], C["blue_bg"], [
            "Methodology swarm", "Domain expert swarms", "Validation swarm", "Reflection swarm",
        ]),
        ("Synthesis layer", C["mem_stroke"], C["mem_bg"], [
            "Graph intelligence", "Evaluation swarm", "Discovery swarm", "Governance swarm",
        ]),
    ]

    h_a = max(card_h(s[2]) for s in row_a)
    h_b = max(card_h(s[2]) for s in row_b)
    h_out = max(card_h(s[2]) for s in out_row)
    w4 = (inner_w - 3 * GAP) // 4
    w3 = (inner_w - 2 * GAP) // 3
    w5 = (inner_w - 4 * GAP) // 5

    tile_h = 62
    pill_h = 34
    row_stride = pill_h + 14 + tile_h + 32
    col_w = (inner_w - 80 - 3 * 24) // 4
    grid_x = M + 40

    # ── layout pass (Y positions only — no drawing) ──
    y = 48
    band1_y = y
    y += 28
    z1y = y
    y += ZONE_PAD
    y_a = y
    y += h_a + FLOW_GAP
    y_b = y
    y += h_b + ZONE_PAD
    z1h = y - z1y
    y += BAND_GAP

    band2_y = y
    y += 28
    z2y = y
    y += ZONE_PAD + 58
    qy = y
    y += 68 + 24 + len(swarm_rows) * row_stride + 24
    banner_y = y
    y += 34
    z2h = y - z2y
    y += BAND_GAP

    flow2_y1 = z2y + z2h
    flow2_y2 = flow2_y1 + FLOW_GAP

    band3_y = flow2_y2 + 16
    z3y = band3_y + 28
    y_out = z3y + ZONE_PAD
    z3h = h_out + 2 * ZONE_PAD
    y = z3y + z3h + BAND_GAP

    flow3_y1 = z3y + z3h
    flow3_y2 = flow3_y1 + FLOW_GAP

    band4_y = flow3_y2 + 16
    z4y = band4_y + 28
    infra_h = 92
    H = z4y + infra_h + 40

    svg_open(out, W, H, "ORION Autonomous Scientific Intelligence Architecture")
    out.append(f'<desc>{esc("ORION end-to-end architecture — landscape overview.")}</desc>')

    band_label(band1_y, "Ingest, governance & knowledge")

    # ── 1 · Ingest & cognition ──
    zone(z1y, z1h, "#FAF9F6")
    x = M
    for i, spec in enumerate(row_a):
        card(x, y_a, w4, h_a, *spec)
        if i < 3:
            h_flow(x + w4, x + w4 + GAP, y_a + h_a // 2)
        x += w4 + GAP
    v_flow(W // 2, y_a + h_a, y_b - 8, "encode & memorise")
    x = M
    for i, spec in enumerate(row_b):
        card(x, y_b, w3, h_b, *spec)
        if i < 2:
            h_flow(x + w3, x + w3 + GAP, y_b + h_b // 2)
        x += w3 + GAP

    band_label(band2_y, "Multi-agent swarm orchestration")

    # ── 2 · Swarm ──
    zone(z2y, z2h, "#F6F5FC")
    add(f'<text x="{W // 2}" y="{z2y + ZONE_PAD + 24}" text-anchor="middle" class="layer-title" fill="{C["ink"]}">Distributed swarm intelligence framework</text>')
    add(f'<text x="{W // 2}" y="{z2y + ZONE_PAD + 50}" text-anchor="middle" class="layer-sub" fill="{C["ink2"]}">Evidence fusion · consensus · MCP context synchronization</text>')
    qw = 340
    add("<g filter=\"url(#shadow)\">")
    add(f'<rect x="{W // 2 - qw // 2}" y="{qy}" width="{qw}" height="60" rx="12" fill="{C["gov_bg"]}" stroke="{C["gov_stroke"]}" stroke-width="1.8"/>')
    add(f'<text x="{W // 2}" y="{qy + 34}" text-anchor="middle" class="layer-title" fill="{C["gov_title"]}">Queen scientific orchestrator</text>')
    add("</g>")

    grid_y = qy + 68 + 24
    for ri, (row_name, rst, rbg, names) in enumerate(swarm_rows):
        ry = grid_y + ri * row_stride
        row_pill(grid_x, ry, 200, row_name, rst)
        tile_y = ry + pill_h + 12
        for ci, name in enumerate(names):
            swarm_tile(grid_x + ci * (col_w + 24), tile_y, col_w, tile_h, name, rbg, rst)

    add(f'<text x="{W // 2}" y="{banner_y + 20}" text-anchor="middle" class="banner-txt">Swarm deliberation · distributed coordination · evidence-weighted consensus</text>')

    v_flow(W // 2, flow2_y1, flow2_y2, "discover & validate")

    band_label(band3_y, "Discovery, validation & synthesis")

    # ── 3 · Output pipeline ──
    zone(z3y, z3h, "#FBFAF7")
    x = M
    for i, spec in enumerate(out_row):
        card(x, y_out, w5, h_out, *spec)
        if i < 4:
            h_flow(x + w5, x + w5 + GAP, y_out + h_out // 2)
        x += w5 + GAP

    v_flow(W // 2, flow3_y1, flow3_y2)

    band_label(band4_y, "Cross-cutting infrastructure")

    # ── 4 · Infrastructure ──
    add(f'<rect x="{M}" y="{z4y}" width="{inner_w}" height="{infra_h}" rx="12" fill="{C["neutral_bg"]}" stroke="{C["neutral_stroke"]}" stroke-width="1.6"/>')
    add(f'<text x="{W // 2}" y="{z4y + 36}" text-anchor="middle" class="infra-line">{esc("MCP coordination  ·  Apache Kafka  ·  workflow orchestration  ·  federated memory  ·  knowledge graph")}</text>')
    add(f'<text x="{W // 2}" y="{z4y + 62}" text-anchor="middle" class="infra-line">{esc("novelty governance  ·  telemetry  ·  execution monitoring  ·  distributed analytics")}</text>')

    return out, W, H


# ─── Portrait (full detail) ──────────────────────────────────────────────────

def build_portrait() -> tuple[list[str], int, int]:
    W, H = 680, 2980
    CX = 340
    MARGIN_X = 30
    BOX_W = 620
    out: list[str] = []

    def add(*lines: str) -> None:
        out.extend(lines)

    def flow_arrow(y1: int, y2: int, label: str) -> None:
        add(f'<line x1="{CX}" y1="{y1}" x2="{CX}" y2="{y2}" stroke="{C["flow"]}" stroke-width="2" fill="none" marker-end="url(#arrow)"/>')
        add(f'<text x="{CX + 14}" y="{(y1 + y2) // 2 + 5}" class="flow-lbl">{esc(label)}</text>')

    def layer_box(y: int, h: int, bg: str, stroke: str, title: str, subtitle: str, title_fill: str, sub_fill: str) -> None:
        add(f'<rect x="{MARGIN_X}" y="{y}" width="{BOX_W}" height="{h}" rx="10" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>')
        add(f'<text x="{CX}" y="{y + 26}" text-anchor="middle" dominant-baseline="central" class="layer-title" fill="{title_fill}">{esc(title)}</text>')
        add(f'<text x="{CX}" y="{y + 44}" text-anchor="middle" dominant-baseline="central" class="layer-sub" fill="{sub_fill}">{esc(subtitle)}</text>')

    def banner(y: int, text: str, stroke: str) -> None:
        add(f'<rect x="48" y="{y}" width="584" height="30" rx="4" fill="#FFFFFF" fill-opacity="0.55" stroke="{stroke}" stroke-width="1.2" stroke-dasharray="4 2"/>')
        add(f'<text x="{CX}" y="{y + 19}" text-anchor="middle" dominant-baseline="central" class="banner-txt">{esc(text)}</text>')

    def cell_fs(label: str, w: int) -> int:
        n = len(label)
        if n > 28 or w < 120:
            return 14
        if n > 22 or w < 140:
            return 15
        return 16

    def cell(x: int, y: int, w: int, h: int, label: str, bg: str, stroke: str, text_fill: str, fs: int | None = None) -> None:
        fs = fs if fs is not None else cell_fs(label, w)
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{bg}" stroke="{stroke}" stroke-width="1"/>')
        add(
            f'<text x="{x + w // 2}" y="{y + h // 2 + 1}" text-anchor="middle" dominant-baseline="central" '
            f'class="cell-txt" fill="{C["body"]}" style="font-size:{fs}px;font-weight:700">{esc(label)}</text>'
        )

    def cell_row(y: int, items: list[tuple[str, int, int]], bg: str, stroke: str, text_fill: str, row_h: int = 40) -> int:
        for label, x, w in items:
            cell(x, y, w, row_h, label, bg, stroke, text_fill)
        return y + row_h

    def swarm_box(x: int, y: int, w: int, h: int, title: str, sub: str, bg: str, stroke: str, title_fill: str, sub_fill: str) -> None:
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="1.2"/>')
        add(f'<text x="{x + w // 2}" y="{y + 21}" text-anchor="middle" dominant-baseline="central" class="swarm-title" fill="{title_fill}">{esc(title)}</text>')
        add(f'<text x="{x + w // 2}" y="{y + 38}" text-anchor="middle" dominant-baseline="central" class="swarm-sub" fill="{sub_fill}">{esc(sub)}</text>')

    svg_open(out, W, H, "ORION Architecture (portrait)")
    out.append(
        f'<desc>{esc("Full vertical ORION pipeline with per-layer capability grids.")}</desc>'
    )

    add(f'<line x1="18" y1="100" x2="18" y2="2675" stroke="{C["flow"]}" stroke-width="1.2" opacity="0.45"/>')
    add(f'<text x="12" y="1390" text-anchor="middle" transform="rotate(-90 12 1390)" class="side-lbl">Data flow</text>')

    add(f'<rect x="190" y="20" width="300" height="56" rx="6" fill="{C["neutral_bg"]}" stroke="{C["neutral_stroke"]}" stroke-width="1.5"/>')
    add(f'<text x="{CX}" y="43" text-anchor="middle" dominant-baseline="central" class="io-title">Research problem</text>')
    flow_arrow(72, 96, "formalize")

    layer_box(100, 210, C["gov_bg"], C["gov_stroke"], "Scientific mission governance layer",
              "Immutability · scope · contamination firewall", C["gov_title"], C["gov_text"])
    cell_row(150, [("Mission ontology lock", 48, 136), ("Domain registry", 196, 136), ("Scope definition", 344, 136), ("Problem formalization", 492, 140)], C["gov_bg"], C["gov_stroke"], C["gov_text"])
    cell_row(198, [("Methodology governance", 48, 136), ("Benchmark governance", 196, 136), ("Evidence governance", 344, 136), ("Reviewer auth. gov.", 492, 140)], C["gov_bg"], C["gov_stroke"], C["gov_text"])
    banner(246, "Contamination firewall · deployment governance · immutability enforcement", "#7F77DD")
    flow_arrow(310, 334, "acquire")

    layer_box(338, 148, C["green_bg"], C["green_stroke"], "Knowledge acquisition layer",
              "Literature retrieval · evidence · citations", C["green_title"], C["green_text"])
    cell_row(388, [("OpenAlex", 48, 86), ("Semantic Scholar", 144, 98), ("arXiv", 252, 68), ("CORE", 330, 68), ("Springer", 408, 80), ("Repositories", 498, 96)], C["green_bg"], C["green_stroke"], C["green_text"])
    flow_arrow(486, 510, "analyse")

    layer_box(514, 162, C["green_bg"], C["green_stroke"], "Ontology-native literature intelligence",
              "Validation · extraction · ecosystem", C["green_title"], C["green_text"])
    cell_row(564, [("Literature validation", 48, 134), ("Methodology extraction", 192, 134), ("Benchmark extraction", 336, 134), ("Exp. design analysis", 480, 142)], C["green_bg"], C["green_stroke"], C["green_text"])
    flow_arrow(676, 700, "encode")

    layer_box(704, 164, C["blue_bg"], C["blue_stroke"], "QIPSR — probabilistic semantic reasoning",
              "Superposition · uncertainty-aware inference", C["blue_title"], C["blue_text"])
    cell_row(754, [("Quantum semantic encoding", 48, 170), ("Probabilistic state modelling", 232, 170), ("Scientific context inference", 416, 196)], C["blue_bg"], C["blue_stroke"], C["blue_text"])
    flow_arrow(868, 892, "traverse")

    layer_box(896, 190, C["blue_bg"], C["blue_stroke"], "HGFC — graph-centric semantic cognition",
              "Topology · temporal evolution · novelty graphs", C["blue_title"], C["blue_text"])
    cell_row(946, [("KG construction", 48, 138), ("Citation traversal", 196, 138), ("Graph retrieval", 344, 138), ("Relationship discovery", 492, 140)], C["blue_bg"], C["blue_stroke"], C["blue_text"])
    flow_arrow(1086, 1110, "memorize")

    layer_box(1114, 162, C["mem_bg"], C["mem_stroke"], "Federated scientific memory",
              "Episodic · semantic · working · lineage", C["mem_title"], C["mem_text"])
    cell_row(1164, [("Episodic memory", 48, 130), ("Semantic memory", 188, 130), ("Working memory", 328, 130), ("Shared memory", 468, 164)], C["mem_bg"], C["mem_stroke"], C["mem_text"])
    flow_arrow(1276, 1300, "orchestrate")

    add(f'<rect x="{MARGIN_X}" y="1304" width="{BOX_W}" height="530" rx="12" fill="#FAFAF8" stroke="{C["ink"]}" stroke-width="1.4" stroke-dasharray="6 3"/>')
    add(f'<text x="{CX}" y="1328" text-anchor="middle" class="layer-title" fill="{C["ink"]}">Multi-agent swarm intelligence</text>')
    add(f'<rect x="230" y="1356" width="220" height="56" rx="8" fill="{C["gov_bg"]}" stroke="{C["gov_stroke"]}" stroke-width="1.8"/>')
    add(f'<text x="{CX}" y="1380" text-anchor="middle" class="swarm-title" fill="{C["gov_title"]}">Queen orchestrator</text>')
    for tx in [155, 263, 395, 527]:
        add(f'<line x1="{CX}" y1="1412" x2="{tx}" y2="1430" stroke="#534AB7" stroke-width="1.2" marker-end="url(#arrow-sm)"/>')
    swarm_box(48, 1430, 214, 52, "Literature intelligence", "Retrieval · synthesis", C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"])
    swarm_box(212, 1430, 102, 52, "Scientific gap", "Gap swarm", C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"])
    swarm_box(334, 1430, 122, 52, "Benchmark", "Benchmark swarm", C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"])
    swarm_box(466, 1430, 122, 52, "Novelty", "Novelty swarm", C["green_bg"], C["green_stroke"], C["green_title"], C["green_text"])
    swarm_box(48, 1506, 214, 52, "Methodology swarm", "Blueprint · protocol", C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"])
    swarm_box(212, 1506, 102, 52, "Domain experts", "Expert swarms", C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"])
    swarm_box(334, 1506, 122, 52, "Validation", "Validation swarm", C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"])
    swarm_box(466, 1506, 122, 52, "Reflection", "Reflection swarm", C["blue_bg"], C["blue_stroke"], C["blue_title"], C["blue_text"])
    swarm_box(48, 1582, 214, 52, "Graph intelligence", "Topology · paths", C["mem_bg"], C["mem_stroke"], C["mem_title"], C["mem_text"])
    swarm_box(212, 1582, 102, 52, "Evaluation", "Eval swarm", C["mem_bg"], C["mem_stroke"], C["mem_title"], C["mem_text"])
    swarm_box(334, 1582, 122, 52, "Discovery", "Discovery swarm", C["mem_bg"], C["mem_stroke"], C["mem_title"], C["mem_text"])
    swarm_box(466, 1582, 122, 52, "Governance", "Governance swarm", C["mem_bg"], C["mem_stroke"], C["mem_title"], C["mem_text"])
    flow_arrow(1834, 1858, "discover")

    layer_box(1862, 120, C["amber_bg"], C["amber_stroke"], "Gap & novelty engine", "Gap intel · opportunity ranking", C["amber_title"], C["amber_text"])
    flow_arrow(2010, 2034, "design")
    layer_box(2038, 120, C["amber_bg"], C["amber_stroke"], "Discovery & design engine", "Blueprint · evaluation · deployment", C["amber_title"], C["amber_text"])
    flow_arrow(2186, 2210, "validate")
    layer_box(2214, 120, C["trust_bg"], C["trust_stroke"], "Trust & validation", "Integrity · reproducibility · audit", C["trust_title"], C["trust_text"])
    flow_arrow(2376, 2400, "synthesize")
    layer_box(2404, 120, C["gov_bg"], C["gov_stroke"], "Report synthesis", "Identity · contribution · verdict", C["gov_title"], C["gov_text"])
    flow_arrow(2594, 2618, "output")

    add(f'<rect x="110" y="2622" width="460" height="56" rx="8" fill="{C["neutral_bg"]}" stroke="{C["neutral_stroke"]}" stroke-width="1.8"/>')
    add(f'<text x="{CX}" y="2643" text-anchor="middle" class="io-title">Final scientific intelligence output</text>')

    layer_box(2708, 120, C["neutral_bg"], C["neutral_stroke"], "Infrastructure layer", "MCP · Kafka · KG · telemetry", C["ink"], C["ink2"])

    return out, W, H


def main() -> None:
    land_lines, lw, lh = build_landscape()
    write(DOCS / "ORION_ARCHITECTURE.svg", land_lines, lw, lh)

    port_lines, pw, ph = build_portrait()
    write(DOCS / "ORION_ARCHITECTURE_PORTRAIT.svg", port_lines, pw, ph)


if __name__ == "__main__":
    main()
