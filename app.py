import asyncio
import html
import json
import re
import sys
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    from dotenv import load_dotenv

    _env_file = Path(__file__).resolve().parent / ".env"
    if _env_file.is_file():
        load_dotenv(_env_file, override=False)
    else:
        load_dotenv(override=False)
except Exception:
    pass

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit.runtime.scriptrunner import get_script_run_ctx

from orion_vnext_system import run_orion_vnext


if get_script_run_ctx() is None:
    print("This app must be run with: streamlit run app.py")
    sys.exit(0)


st.set_page_config(
    page_title="ORION vNext",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        div[data-testid="stSidebar"],
        section[data-testid="stSidebar"],
        aside[data-testid="stSidebar"],
        [data-testid="stSidebarNav"],
        div[data-testid="collapsedControl"],
        div[data-testid="stSidebarCollapsedControl"],
        div[data-testid="stCollapseSidebar"] button {
            display: none !important;
            visibility: hidden !important;
            width: 0 !important;
            min-width: 0 !important;
            max-width: 0 !important;
        }
        .stSidebar,
        aside.stSidebar,
        div.stSidebar {
            display: none !important;
        }
        div[data-testid="stAppViewContainer"] .stMainBlockContainer.block-container {
            max-width: 100%;
            padding-left: 3rem !important;
            padding-right: 3rem !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] section.main,
        div[data-testid="stAppViewContainer"] section.main {
            margin-left: 0 !important;
            width: 100% !important;
            max-width: 100% !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        header[data-testid="stHeader"] {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False, ttl=120)
def refs_to_dataframe(refs: list) -> pd.DataFrame:
    if not refs:
        return pd.DataFrame(
            columns=["Title", "Year", "Citations", "Relevance Score", "Methodology", "Benchmark Importance", "Domain Alignment", "URL"]
        )
    rows = []
    for ref in refs:
        title = ref.get("title", "Unknown")
        year = ref.get("year")
        if year in (None, "", "Unknown"):
            pub = ref.get("published")
            if pub:
                ys = str(pub).strip()
                year = ys[:4] if len(ys) >= 4 and ys[:4].isdigit() else ys
            else:
                year = "Unknown"
        citations = int(str(ref.get("citations", "0")).strip() or 0)
        rel = float(ref.get("relevance_score", 0.0) or 0.0)
        domain_align = ref.get("domain_alignment")
        if not domain_align:
            domain_align = "High" if rel >= 0.75 else "Moderate" if rel >= 0.5 else "Low"
        family = str(ref.get("methodology_family") or "").strip()
        paper_m = str(ref.get("methodology") or "").strip()
        if family and paper_m and family != paper_m:
            meth_display = f"{family} — {paper_m[:90]}"
        else:
            meth_display = family or paper_m
        metrics = ", ".join(ref.get("reported_metrics") or [])[:60]
        datasets = ", ".join(ref.get("mentioned_datasets") or [])[:60]
        bench = " · ".join(x for x in (datasets, metrics) if x) or (
            ref.get("benchmark_importance")
            or ("High" if citations >= 100 else "Medium" if citations >= 25 else "Emerging")
        )
        rows.append(
            {
                "Title": title,
                "Year": year,
                "Citations": citations,
                "Relevance Score": rel,
                "Methodology": meth_display,
                "Benchmark Importance": bench,
                "Domain Alignment": domain_align,
                "URL": ref.get("url", ""),
            }
        )
    return pd.DataFrame(rows)


def _split_h2_sections(markdown_text: str) -> List[Tuple[str, str]]:
    """Split markdown on level-2 headings (## ) into (title, body) pairs."""
    text = markdown_text or ""
    if not text.strip():
        return []
    parts = re.split(r"\n(?=## [^#])", text)
    out: List[Tuple[str, str]] = []
    for block in parts:
        block = block.strip()
        if not block:
            continue
        lines = block.splitlines()
        if lines[0].startswith("## "):
            title = lines[0][3:].strip()
            body = "\n".join(lines[1:]).strip()
        else:
            title = "Preamble"
            body = block
        out.append((title, body))
    return out


def _literature_trends_df(lit_intel: Dict[str, Any]) -> pd.DataFrame:
    rows = lit_intel.get("year_trend_counts") or []
    if isinstance(rows, list) and rows:
        return pd.DataFrame(rows)
    return pd.DataFrame(columns=["year", "count"])


st.title("ORION vNext")
st.caption("Outputs below refresh only after each run; nothing here is a fixed demo narrative.")

st.subheader("Controls")
c1, c2, c3 = st.columns([1, 1, 1])
with c1:
    strict_domain_lock = st.toggle("Strict domain lock", value=True)
with c2:
    agent_mode = st.selectbox("Agent mode", options=["hybrid", "normal", "powerful"], index=0)
with c3:
    show_raw_json = st.toggle("Show raw JSON", value=False)

st.subheader("Inputs")
topic = st.text_area("Research topic / mission", value="", height=110, placeholder="Describe the scientific question or objective.")
constraints = st.text_area("Constraints (comma-separated optional)", value="", height=80, placeholder="e.g. low compute, public data only")

if "last_result" not in st.session_state:
    st.session_state.last_result = None

with st.form("run_orion_form", clear_on_submit=False):
    submitted = st.form_submit_button("Run pipeline", type="primary")

if submitted:
    if not (topic or "").strip():
        st.error("Enter a research topic.")
    else:
        started_at = datetime.now()
        with st.spinner("Running ORION vNext…"):
            try:
                result = asyncio.run(
                    run_orion_vnext(
                        topic=(topic or "").strip(),
                        user_id="",
                        strict_domain_lock=strict_domain_lock,
                        agent_mode=agent_mode,
                        selected_domains=[],
                        constraints=(constraints or "").strip(),
                        goals="",
                    )
                )
                st.session_state.last_result = result
                st.success(f"Finished in {datetime.now() - started_at}.")
            except Exception as exc:
                st.error(f"Run failed: {exc}")
                st.code(traceback.format_exc(), language="text")

if not st.session_state.last_result:
    st.info("Run the pipeline to populate this dashboard.")
else:
    result: Dict[str, Any] = st.session_state.last_result
    refs_raw = result.get("ranked_references") or result.get("literature_references") or []
    refs_df = refs_to_dataframe(refs_raw)
    profiling = result.get("profiling") or {}
    stages = profiling.get("stage_seconds") or {}
    total_s = stages.get("total")
    lit_intel = result.get("literature_intelligence") or {}
    bench = result.get("benchmark_intelligence") or {}
    warnings = result.get("research_pipeline_warnings") or []
    recency = result.get("literature_recency_policy") or {}
    combined = result.get("combined_constraints_profile") or {}

    st.markdown("## Run snapshot")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Retrieved references (this run)", int(len(refs_raw)))
    with m2:
        st.metric("Total runtime (s)", f"{float(total_s):.2f}" if total_s is not None else "—")
    with m3:
        sat = lit_intel.get("research_saturation_estimate")
        st.metric("Saturation estimate (literature intel)", sat if sat is not None else "—")
    with m4:
        st.metric("Pipeline warnings", len(warnings))

    if warnings:
        with st.expander("Pipeline warnings", expanded=True):
            for w in warnings:
                st.write(f"- {w}")

    pc1, pc2, pc3 = st.columns(3)
    n_refs = max(1, len(refs_raw))
    pc1.progress(min(1.0, n_refs / 40.0), text="Reference volume (normalized to 40)")
    sat_f = float(lit_intel.get("research_saturation_estimate") or 0.0)
    pc2.progress(min(1.0, max(0.0, 1.0 - sat_f)), text="Diversity proxy (1 − saturation)")
    bl = bench.get("mandatory_baselines") or []
    pc3.progress(min(1.0, len(bl) / 8.0), text="Baseline list length (normalized to 8)")

    tabs = st.tabs(
        [
            "Executive summary & mission",
            "Literature",
            "Synthesis & governor report",
            "Runtime",
            "Benchmarks",
            "Explainability & diagnostics",
            "Agents & council",
            "Publication",
            "Constraints profile",
            "Recency policy & raw fields",
        ]
    )

    with tabs[0]:
        st.markdown(result.get("executive_summary") or "_No executive summary._")
        st.markdown("### Mission")
        st.code(result.get("mission") or "", language="text")
        st.markdown("### Goals")
        st.code(str(result.get("goals") or ""), language="text")
        st.markdown("### Routed agents")
        st.write(result.get("routed_domain_agents") or [])
        st.markdown("### Selected domains")
        st.write(result.get("selected_domains") or [])

    with tabs[1]:
        policy = recency if isinstance(recency, dict) else {}
        st.caption(
            f"Recency policy from run: min year ≥ {policy.get('min_publication_year', '—')} "
            f"(window {policy.get('year_window', '—')} years)."
        )
        if refs_df.empty:
            st.info(
                "No reference rows. Check logs (`literature_retrieval metrics=`), OpenAlex mailto / git email, "
                "Semantic Scholar (403 may mean invalid API key — ORION can retry without key), arXiv, and tier flags."
            )
        st.dataframe(refs_df, use_container_width=True, hide_index=True)
        trend_df = _literature_trends_df(lit_intel if isinstance(lit_intel, dict) else {})
        if not trend_df.empty:
            st.markdown("### Citations by publication year (from ranked metadata)")
            st.altair_chart(
                alt.Chart(trend_df).mark_bar().encode(x="year:O", y="count:Q", tooltip=["year", "count"]).properties(height=260),
                use_container_width=True,
            )
        st.markdown("### Literature intelligence (JSON)")
        st.json(lit_intel if isinstance(lit_intel, dict) else {})

    with tabs[2]:
        formatted = (result.get("structured_synthesis") or result.get("formatted_report") or "").strip()
        final_rep = (result.get("final_report") or "").strip()
        st.markdown("### Research proposal (ORION schema)")
        rp = (result.get("research_proposal_markdown") or "").strip()
        if rp:
            st.markdown(
                f"<pre style='white-space:pre-wrap;font-size:0.92rem;'>{html.escape(rp[:80000])}</pre>",
                unsafe_allow_html=True,
            )
        else:
            st.caption("No `research_proposal_markdown` in this result (re-run pipeline with current ORION).")
        st.markdown("### Structured synthesis (dynamic)")
        if formatted:
            st.markdown(f"<pre style='white-space:pre-wrap;font-size:0.92rem;'>{html.escape(formatted)}</pre>", unsafe_allow_html=True)
        else:
            st.info("No structured synthesis in this result payload.")
        st.markdown("### Governor / primary report")
        if final_rep:
            st.markdown(f"<pre style='white-space:pre-wrap;font-size:0.92rem;'>{html.escape(final_rep[:50000])}</pre>", unsafe_allow_html=True)
        else:
            st.info("No final report text.")
        sections = _split_h2_sections(formatted)
        if len(sections) > 1:
            st.markdown("### Browse structured sections (H2)")
            titles = [s[0] for s in sections]
            pick = st.selectbox("Section", titles, index=min(len(titles) - 1, 0))
            for title, body in sections:
                if title == pick:
                    st.markdown(f"<pre style='white-space:pre-wrap;font-size:0.9rem;'>{html.escape(body[:30000])}</pre>", unsafe_allow_html=True)
                    break

    with tabs[3]:
        stage_df = pd.DataFrame([{"Component": k, "Seconds": v} for k, v in stages.items()])
        st.dataframe(stage_df, use_container_width=True, hide_index=True)
        if not stage_df.empty and "Seconds" in stage_df.columns:
            fig = px.bar(stage_df, x="Component", y="Seconds", title="Stage timings (this run)")
            st.plotly_chart(fig, use_container_width=True)
        st.json({"memory_mb": profiling.get("memory_mb"), "cpu_percent": profiling.get("cpu_percent"), "api_latency": profiling.get("api_latency_seconds")})

    with tabs[4]:
        st.markdown("### Mandatory baselines (from run)")
        st.write(bench.get("mandatory_baselines") or [])
        st.markdown("### Benchmark risks (from run)")
        st.write(bench.get("benchmark_risks") or [])

    with tabs[5]:
        st.markdown("### Semantic consistency")
        st.code(result.get("semantic_consistency_signal") or "", language="text")
        st.markdown("### Explainability trace")
        st.code(result.get("explainability_trace") or "", language="text")
        st.markdown("### Failure diagnostics")
        st.code(result.get("failure_diagnostics") or "", language="text")

    with tabs[6]:
        st.markdown("### Scientific council")
        st.code(result.get("scientific_council") or "", language="text")
        st.markdown("### Integrity")
        st.code(result.get("integrity_report") or "", language="text")
        st.markdown("### Hallucination prevention")
        st.code(result.get("hallucination_report") or "", language="text")

    with tabs[7]:
        st.markdown(result.get("publication_readiness") or "_No publication readiness text._")
        st.markdown("### Venue / index recommendations")
        st.markdown(result.get("scopus_recommendations") or "_None._")
        st.markdown("### Impact estimate")
        st.markdown(result.get("impact_estimate") or "_None._")
        st.markdown("### Novelty validation (text)")
        st.code(result.get("novelty_validation") or "", language="text")

    with tabs[8]:
        if isinstance(combined, dict):
            st.json(combined)
        else:
            st.write(combined)

    with tabs[9]:
        st.json(recency if isinstance(recency, dict) else {})
        with st.expander("Full `literature_intelligence`"):
            st.json(lit_intel if isinstance(lit_intel, dict) else {})

    if show_raw_json:
        st.subheader("Raw result JSON")
        st.code(json.dumps(result, indent=2, ensure_ascii=True), language="json")
