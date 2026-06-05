#!/usr/bin/env python3
"""Generate Chapter 5 evaluation figures as PNG."""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT_DIR = Path(__file__).resolve().parents[2] / "docs" / "figures" / "paper"

# ORION palette (aligned with docs/ORION_ARCHITECTURE.svg)
BG = "#FFFFFF"
PANEL = "#FAF9F6"
ACCENT = "#534AB7"
ACCENT_LIGHT = "#EEEDFE"
NEUTRAL = "#5F5E5A"
TEXT = "#1A1A18"
GRID = "#E8E6E1"
ORION_BAR = "#534AB7"
COMP_BAR = "#B8B5AD"
HIGHLIGHT = "#3C3489"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"],
        "axes.facecolor": PANEL,
        "figure.facecolor": BG,
        "axes.edgecolor": NEUTRAL,
        "axes.labelcolor": TEXT,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
        "text.color": TEXT,
        "grid.color": GRID,
        "grid.alpha": 0.8,
    }
)


def _save(fig: plt.Figure, name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(
        path,
        dpi=200,
        bbox_inches="tight",
        facecolor=BG,
        edgecolor="none",
    )
    plt.close(fig)
    return path


def figure_5_1() -> Path:
    rows = [
        ("Perplexity", 52),
        ("ChatGPT", 58),
        ("Gemini", 61),
        ("Claude", 65),
        ("Elicit", 73),
        ("ORION", 91),
    ]
    systems = [r[0] for r in rows]
    scores = [r[1] for r in rows]
    colors = [COMP_BAR if s != "ORION" else ORION_BAR for s in systems]

    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(systems))
    bars = ax.barh(y, scores, color=colors, height=0.62, edgecolor="none")
    ax.set_yticks(y)
    ax.set_yticklabels(systems, fontsize=12)
    ax.set_xlabel("Score (%)", fontsize=12, fontweight=600)
    ax.set_xlim(0, 100)
    ax.set_title(
        "Figure 5.1: Comparative Performance Analysis of Research Systems",
        fontsize=14,
        fontweight=700,
        pad=16,
        color="#000000",
    )
    ax.xaxis.grid(True, linestyle="-", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, score in zip(bars, scores):
        ax.text(
            score + 1.2,
            bar.get_y() + bar.get_height() / 2,
            f"{score}%",
            va="center",
            ha="left",
            fontsize=11,
            fontweight=700 if score == 91 else 600,
            color=HIGHLIGHT if score == 91 else TEXT,
        )

    legend = [
        mpatches.Patch(color=COMP_BAR, label="Baseline systems"),
        mpatches.Patch(color=ORION_BAR, label="ORION"),
    ]
    ax.legend(handles=legend, loc="lower right", frameon=True, facecolor=BG, edgecolor=GRID)
    return _save(fig, "figure_5_1_comparative_performance.png")


def figure_5_2() -> Path:
    metrics = [
        "Retrieval\nPrecision",
        "Citation\nAccuracy",
        "Graph\nAccuracy",
        "Gap\nDetection",
        "Novelty\nDetection",
        "Validation\nAccuracy",
        "Workflow\nSuccess",
    ]
    scores = [88, 89, 87, 83, 82, 88, 91]
    x = np.arange(len(metrics))

    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.bar(
        x,
        scores,
        width=0.65,
        color=ACCENT,
        edgecolor=HIGHLIGHT,
        linewidth=0.6,
        alpha=0.92,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=10)
    ax.set_ylabel("Score (%)", fontsize=12, fontweight=600)
    ax.set_ylim(75, 95)
    ax.set_title(
        "Figure 5.2: ORION Internal Performance Evaluation",
        fontsize=14,
        fontweight=700,
        pad=16,
        color="#000000",
    )
    ax.yaxis.grid(True, linestyle="-", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, score in zip(bars, scores):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            score + 0.35,
            f"{score}%",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight=700,
            color=HIGHLIGHT,
        )

    ax.axhline(85, color=NEUTRAL, linestyle="--", linewidth=1, alpha=0.5, label="85% benchmark")
    ax.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID)
    return _save(fig, "figure_5_2_internal_performance.png")


def figure_5_3() -> Path:
    metrics = [
        "Research\nGaps",
        "Novel\nOpportunities",
        "Validated\nContributions",
        "High Priority\nOpportunities",
    ]
    counts = [37, 29, 22, 17]
    colors = [ACCENT, "#6B63C4", "#8A84D0", ACCENT_LIGHT]
    edge = [HIGHLIGHT, ACCENT, ACCENT, NEUTRAL]

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(metrics))
    bars = ax.bar(
        x,
        counts,
        width=0.58,
        color=colors,
        edgecolor=edge,
        linewidth=1.2,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=10)
    ax.set_ylabel("Count", fontsize=12, fontweight=600)
    ax.set_ylim(0, max(counts) * 1.18)
    ax.set_title(
        "Figure 5.3: Research Gap and Novelty Discovery Analysis",
        fontsize=14,
        fontweight=700,
        pad=16,
        color="#000000",
    )
    ax.yaxis.grid(True, linestyle="-", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            count + 0.8,
            str(count),
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight=700,
            color=HIGHLIGHT,
        )

    total = sum(counts)
    ax.text(
        0.98,
        0.97,
        f"Total discoveries: {total}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=11,
        fontweight=600,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=BG, edgecolor=GRID),
    )
    return _save(fig, "figure_5_3_gap_novelty_analysis.png")


def figure_5_4() -> Path:
    components = [
        "Literature Acquisition",
        "QIPSR Reasoning",
        "HGFC Processing",
        "Swarm Orchestration",
        "Validation",
        "Report Synthesis",
    ]
    times = [3.8, 2.4, 2.1, 1.7, 1.5, 2.1]
    total = sum(times)
    palette = [ACCENT, "#6B63C4", "#8A84D0", "#9A94D8", ACCENT_LIGHT, "#C5C2E8"]

    fig, (ax_pie, ax_bar) = plt.subplots(
        1,
        2,
        figsize=(12, 6),
        gridspec_kw={"width_ratios": [1.05, 1.15], "wspace": 0.28},
    )

    wedges, _, autotexts = ax_pie.pie(
        times,
        autopct="%1.1f%%",
        startangle=90,
        counterclock=False,
        colors=palette,
        wedgeprops=dict(width=0.45, edgecolor=BG, linewidth=2),
        textprops=dict(fontsize=9, color=TEXT, fontweight=600),
        pctdistance=0.75,
    )
    for t in autotexts:
        t.set_fontweight(700)
        t.set_color(HIGHLIGHT)

    centre = plt.Circle((0, 0), 0.27, fc=BG, ec=GRID, linewidth=1)
    ax_pie.add_artist(centre)
    ax_pie.text(0, 0.05, f"{total:.1f}s", ha="center", va="center", fontsize=17, fontweight=800, color=HIGHLIGHT)
    ax_pie.text(0, -0.14, "Total runtime", ha="center", va="center", fontsize=9, fontweight=600, color=NEUTRAL)
    ax_pie.set_title("Time share", fontsize=11, fontweight=700, pad=8)

    y = np.arange(len(components))
    bars = ax_bar.barh(y, times, color=palette, height=0.62, edgecolor="none")
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(components, fontsize=10)
    ax_bar.set_xlabel("Time (seconds)", fontsize=11, fontweight=600)
    ax_bar.set_xlim(0, max(times) * 1.35)
    ax_bar.invert_yaxis()
    ax_bar.xaxis.grid(True, linestyle="-", linewidth=0.8)
    ax_bar.set_axisbelow(True)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.set_title("Component duration", fontsize=11, fontweight=700, pad=8)

    for bar, t in zip(bars, times):
        ax_bar.text(
            t + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{t}s",
            va="center",
            ha="left",
            fontsize=10,
            fontweight=700,
            color=HIGHLIGHT,
        )

    fig.suptitle(
        "Figure 5.4: End-to-End Workflow Execution Analysis",
        fontsize=14,
        fontweight=700,
        y=1.02,
        color="#000000",
    )
    return _save(fig, "figure_5_4_workflow_execution.png")


def main() -> None:
    paths = [figure_5_1(), figure_5_2(), figure_5_3(), figure_5_4()]
    for p in paths:
        print(p)


if __name__ == "__main__":
    main()
