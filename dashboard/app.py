"""Zippto Night Owl — Enterprise Analytics Command Center (Structural Redesign).

Three distinct visual architectures united under one Obsidian-Navy SaaS design system:
1. Executive Command Center — Editorial Split Masthead, 3-Act Profitability Story,
   Day vs. Night Face-Off, Interactive City Quadrant Studio, and 3-Phase Decision Stage.
2. Shared Night Hub Simulator — Split 38/62 Product Workbench with live Break-Even
   Sensitivity Curve, Before→After Bullet Gauge, and Scenario Race Lollipop Chart.
3. Profit Bridge — Boardroom CFO Financial Statement with shaded Actual vs. Hypothetical
   Waterfall centerpiece, Favourable/Unfavourable Hairline Ledger, and Decision Brief.

Preserves all original datasets, verified M1–M4 calculations, sidebar filters, CSV
downloads, Health Score formula, Night Hotspot Explorer, and AI Business Insights.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent
if str(DASHBOARD_DIR) not in sys.path:
    sys.path.insert(0, str(DASHBOARD_DIR))

from analytics import (  # noqa: E402
    SCENARIO_PRESETS,
    build_profit_bridge_ledger,
    build_scenario_comparison,
    build_sensitivity_curve,
    compute_night_health_score,
    format_hour_window,
    format_inr_compact,
    format_inr_exact,
    generate_ai_insights,
    get_scoped_metrics,
    load_operational_data,
    load_reports,
    simulate_shared_night_hub,
)
from charts import (  # noqa: E402
    make_breakeven_sensitivity_chart,
    make_cfo_profit_bridge,
    make_city_impact_delta_chart,
    make_city_quadrant_chart,
    make_day_night_dumbbell,
    make_day_vs_night_chart,
    make_experiment_chart,
    make_hotspot_heatmap,
    make_hourly_profit_chart,
    make_hub_bullet_gauge,
    make_masthead_health_ring,
    make_night_contribution_chart,
    make_scenario_race_chart,
)

# ---------------------------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Zippto Night Owl | Executive Command Center",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# SHARED OBSIDIAN-NAVY DESIGN SYSTEM
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg-obsidian: #050B16;
    --bg-surface: #0B1526;
    --bg-elevated: #101D34;
    --hairline: rgba(148, 163, 184, 0.16);
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;
    --cyan: #38BDF8;
    --indigo: #818CF8;
    --emerald: #10B981;
    --amber: #F59E0B;
    --rose: #F43F5E;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse 60% 38% at 8% 0%, rgba(56,189,248,0.09) 0%, transparent 62%),
        radial-gradient(ellipse 52% 38% at 92% 2%, rgba(129,140,248,0.11) 0%, transparent 58%),
        var(--bg-obsidian);
    color: var(--text-primary);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #070F1F 0%, #050B16 100%);
    border-right: 1px solid var(--hairline);
}

header[data-testid="stHeader"] {
    background: rgba(5, 11, 22, 0.88) !important;
    backdrop-filter: blur(8px);
}

[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 4.75rem !important;
    padding-bottom: 2.8rem;
    max-width: 1480px;
}

.mono { font-family: 'JetBrains Mono', monospace; font-variant-numeric: tabular-nums; }
.display { font-family: 'Space Grotesk', 'Plus Jakarta Sans', sans-serif; }
.t-pos { color: #34D399; }
.t-neg { color: #FB7185; }
.t-warn { color: #FBBF24; }
.t-cyan { color: #38BDF8; }
.t-muted { color: #64748B; }

/* Persistent Visible Horizontal Top Navigation Bar */
.top-nav-label {
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #38BDF8;
    margin: 0 0 0.35rem 0.15rem;
}

[data-testid="stTabs"] {
    position: relative;
    z-index: 20;
    width: 100%;
    overflow: visible !important;
    margin-bottom: 1.05rem;
}

[data-testid="stTabs"] [role="tablist"],
div[data-baseweb="tab-list"] {
    display: flex !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 0.4rem !important;
    width: 100% !important;
    min-height: 48px !important;
    overflow: visible !important;
    visibility: visible !important;
    opacity: 1 !important;
    background: #0B1526 !important;
    border: 1px solid rgba(56, 189, 248, 0.28) !important;
    border-radius: 14px !important;
    padding: 0.4rem 0.45rem !important;
    box-shadow: 0 8px 24px rgba(2, 6, 23, 0.45) !important;
}

[data-testid="stTabs"] button[role="tab"],
[data-testid="stTab"],
button[data-baseweb="tab"] {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    visibility: visible !important;
    opacity: 1 !important;
    flex: 0 1 auto !important;
    white-space: nowrap !important;
    height: auto !important;
    min-height: 36px !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    line-height: 1.25 !important;
    padding: 0.5rem 1.05rem !important;
    color: #CBD5E1 !important;
    background: rgba(16, 29, 52, 0.55) !important;
    border: 1px solid rgba(148, 163, 184, 0.16) !important;
    border-radius: 10px !important;
    cursor: pointer !important;
}

[data-testid="stTabs"] button[role="tab"]:hover,
[data-testid="stTab"]:hover,
button[data-baseweb="tab"]:hover {
    color: #F8FAFC !important;
    background: rgba(56, 189, 248, 0.14) !important;
    border-color: rgba(56, 189, 248, 0.42) !important;
}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"],
[data-testid="stTab"][aria-selected="true"],
button[data-baseweb="tab"][aria-selected="true"] {
    color: #FFFFFF !important;
    background: linear-gradient(90deg, rgba(56, 189, 248, 0.34), rgba(129, 140, 248, 0.34)) !important;
    border-color: #38BDF8 !important;
    box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.45) !important;
}

[data-testid="stTabsScrollLeft"],
[data-testid="stTabsScrollRight"] {
    display: none !important;
}

div[data-baseweb="tab-border"],
div[data-baseweb="tab-highlight"] {
    display: none !important;
}

/* ---------- SECTION 1: EDITORIAL MASTHEAD & STORY ---------- */
.masthead-wrap {
    background: linear-gradient(125deg, #091529 0%, #0E1F3B 58%, #1A2348 100%);
    border: 1px solid rgba(56,189,248,0.28);
    border-radius: 22px;
    padding: 1.75rem 2.1rem 1.45rem 2.1rem;
    box-shadow: 0 24px 56px rgba(2,6,23,0.58), inset 0 1px 0 rgba(255,255,255,0.06);
    margin-bottom: 0.85rem;
}
.mh-eyebrow {
    font-size: 0.7rem; font-weight: 800; letter-spacing: 0.16em;
    text-transform: uppercase; color: #38BDF8; margin-bottom: 0.32rem;
}
.mh-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.75rem; font-weight: 700; color: #F8FAFC;
    line-height: 1.04; letter-spacing: -0.03em; margin: 0;
}
.mh-sub {
    font-size: 1.08rem; font-weight: 600; color: #A5B4FC; margin: 0.25rem 0 0.7rem 0;
}
.mh-thesis {
    font-size: 1.0rem; color: #E2E8F0; line-height: 1.48;
    border-left: 3px solid #F43F5E; padding-left: 0.85rem; margin: 0.35rem 0 0.85rem 0;
}
.mh-meta { display: flex; flex-wrap: wrap; gap: 0.45rem; }
.chip {
    font-size: 0.72rem; font-weight: 600; padding: 0.24rem 0.66rem;
    border-radius: 999px; background: rgba(5,11,22,0.55);
    border: 1px solid var(--hairline); color: #CBD5E1;
}
.chip-cyan { border-color: rgba(56,189,248,0.4); color: #BAE6FD; }
.chip-rose { border-color: rgba(244,63,94,0.45); color: #FECDD3; }
.chip-em { border-color: rgba(16,185,129,0.45); color: #A7F3D0; }
.chip-am { border-color: rgba(245,158,11,0.45); color: #FDE68A; }

/* 3-Act Story Strip (Horizontal narrative flow — NOT generic KPI cards) */
.story-strip {
    display: grid;
    grid-template-columns: 1fr 34px 1.15fr 34px 1.1fr;
    align-items: stretch;
    gap: 0.4rem;
    background: rgba(11,21,38,0.88);
    border: 1px solid var(--hairline);
    border-radius: 18px;
    padding: 1.15rem 1.35rem;
    margin: 0.55rem 0 0.9rem 0;
}
.story-act { padding: 0.2rem 0.5rem; }
.story-act-num {
    font-size: 0.66rem; font-weight: 800; letter-spacing: 0.14em;
    text-transform: uppercase; color: #38BDF8; margin-bottom: 0.35rem;
}
.story-big {
    font-family: 'JetBrains Mono', monospace; font-size: 1.95rem; font-weight: 700;
    color: #F8FAFC; line-height: 1.12; letter-spacing: -0.02em;
}
.story-detail {
    font-size: 0.79rem; color: #94A3B8; line-height: 1.5; margin-top: 0.38rem;
}
.story-arrow {
    display: flex; align-items: center; justify-content: center;
    font-size: 1.35rem; color: #475569; font-weight: 700;
}
.ratio-bar {
    height: 10px; border-radius: 999px; overflow: hidden;
    display: flex; background: rgba(30,41,59,0.9); margin: 0.55rem 0 0.35rem 0;
}

/* Single-Bar Health Composition Meter */
.health-meter-wrap {
    background: rgba(11,21,38,0.8);
    border-top: 1px solid var(--hairline);
    border-bottom: 1px solid var(--hairline);
    padding: 0.78rem 1.15rem;
    margin: 0.2rem 0 1.2rem 0;
}
.meter-track {
    height: 14px; width: 100%; border-radius: 999px; overflow: hidden;
    display: flex; background: rgba(30,41,59,0.88); margin: 0.45rem 0;
}
.meter-legend {
    display: flex; flex-wrap: wrap; justify-content: space-between;
    gap: 0.75rem; font-size: 0.77rem; color: #CBD5E1;
}

/* Section Label (Minimal hairline editorial heading) */
.ed-head {
    display: flex; align-items: baseline; justify-content: space-between;
    border-bottom: 1px solid var(--hairline);
    padding-bottom: 0.42rem; margin: 1.55rem 0 0.9rem 0;
}
.ed-head-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.26rem; font-weight: 700; color: #F8FAFC; letter-spacing: -0.015em;
}
.ed-head-kicker {
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.1em;
    text-transform: uppercase; color: #38BDF8;
}

/* City Spotlight Micro-Funnel */
.city-funnel {
    background: linear-gradient(165deg, rgba(16,29,52,0.94), rgba(7,14,26,0.98));
    border: 1px solid var(--hairline);
    border-radius: 16px; padding: 1.15rem 1.25rem;
}
.funnel-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 0.5rem 0; border-bottom: 1px dashed rgba(148,163,184,0.16);
    font-size: 0.84rem;
}
.funnel-row:last-child { border-bottom: none; }

/* Boardroom Decision Stage with 3-Phase Timeline */
.board-stage {
    background: linear-gradient(135deg, #0D1B33 0%, #142246 58%, #0C1A30 100%);
    border: 1px solid rgba(56,189,248,0.42);
    border-radius: 20px; padding: 1.65rem 2rem; margin-top: 1.2rem;
    box-shadow: 0 20px 44px rgba(2,6,23,0.52);
}
.board-kicker {
    font-size: 0.7rem; font-weight: 800; letter-spacing: 0.15em;
    text-transform: uppercase; color: #38BDF8; margin-bottom: 0.35rem;
}
.board-headline {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.72rem; font-weight: 700; color: #F8FAFC;
    line-height: 1.18; margin: 0 0 0.45rem 0;
}
.timeline-grid {
    display: grid; grid-template-columns: repeat(3, 1fr);
    gap: 1.1rem; margin-top: 1.15rem; padding-top: 1.05rem;
    border-top: 1px solid rgba(148,163,184,0.2);
}
.tl-step-tag {
    font-size: 0.67rem; font-weight: 800; letter-spacing: 0.12em;
    text-transform: uppercase; margin-bottom: 0.28rem;
}
.tl-step-title { font-size: 0.96rem; font-weight: 700; color: #F8FAFC; margin-bottom: 0.25rem; }
.tl-step-body { font-size: 0.79rem; color: #CBD5E1; line-height: 1.48; }

/* ---------- SECTION 2: SIMULATOR WORKBENCH ---------- */
.wb-blueprint {
    border-radius: 14px; padding: 0.85rem 1.05rem;
    background: rgba(11,21,38,0.92);
    border: 1px solid var(--hairline);
    border-left: 4px solid var(--bp-col, #38BDF8);
    margin-bottom: 0.4rem;
}
.wb-blueprint-active {
    background: linear-gradient(135deg, rgba(16,33,61,0.98), rgba(11,21,38,0.98));
    border-color: var(--bp-col, #38BDF8);
    box-shadow: 0 0 0 1px var(--bp-col, #38BDF8);
}
.wb-console {
    background: rgba(9,17,32,0.96);
    border: 1px solid rgba(148,163,184,0.18);
    border-radius: 18px;
    padding: 1.15rem 1.25rem;
}
.wb-group-label {
    font-size: 0.67rem; font-weight: 800; letter-spacing: 0.12em;
    text-transform: uppercase; color: #38BDF8;
    border-bottom: 1px solid rgba(148,163,184,0.14);
    padding-bottom: 0.28rem; margin: 0.7rem 0 0.55rem 0;
}
.wb-theatre {
    background: linear-gradient(165deg, #0D1930 0%, #091224 100%);
    border: 1px solid rgba(56,189,248,0.28);
    border-radius: 18px;
    padding: 1.25rem 1.45rem;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
}
.wb-hero-row {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 0.9rem;
    padding-bottom: 0.75rem; border-bottom: 1px solid var(--hairline);
}
.wb-hero-num {
    font-family: 'JetBrains Mono', monospace; font-size: 2.05rem;
    font-weight: 700; line-height: 1.1;
}
.wb-verdict {
    margin-top: 0.55rem; padding: 0.72rem 0.95rem;
    border-radius: 10px; font-size: 0.82rem; color: #E2E8F0; line-height: 1.48;
    background: rgba(5,11,22,0.62); border-left: 4px solid var(--vd-col, #38BDF8);
}

/* ---------- SECTION 3: CFO FINANCIAL STATEMENT ---------- */
.cfo-sheet-head {
    display: flex; flex-wrap: wrap; justify-content: space-between;
    align-items: flex-end; gap: 1rem;
    border-top: 3px solid #38BDF8;
    border-bottom: 1px solid rgba(248,250,252,0.22);
    padding: 1.05rem 0.2rem 0.95rem 0.2rem;
    margin-bottom: 0.9rem;
}
.cfo-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.85rem; font-weight: 700; color: #F8FAFC;
    letter-spacing: -0.02em; margin: 0;
}
.cfo-seal {
    display: flex; align-items: center; gap: 1.15rem;
    font-family: 'JetBrains Mono', monospace;
}
.cfo-seal-item { text-align: right; }
.cfo-seal-lbl {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.65rem; font-weight: 800; letter-spacing: 0.1em;
    text-transform: uppercase; color: #64748B;
}
.cfo-canvas {
    background: linear-gradient(180deg, rgba(11,21,38,0.92), rgba(7,14,26,0.96));
    border: 1px solid var(--hairline);
    border-radius: 18px; padding: 0.8rem 0.95rem 0.4rem 0.95rem;
    margin-bottom: 1.15rem;
}
.ledger-section-title {
    font-size: 0.72rem; font-weight: 800; letter-spacing: 0.12em;
    text-transform: uppercase; padding: 0.35rem 0;
    border-bottom: 1px solid rgba(148,163,184,0.25); margin: 0.5rem 0 0.2rem 0;
}
.ledger-row {
    display: grid; grid-template-columns: 1.55fr 1fr 0.72fr;
    align-items: center; gap: 0.65rem;
    padding: 0.56rem 0; border-bottom: 1px solid rgba(148,163,184,0.11);
}
.ledger-bar-bg {
    height: 7px; width: 100%; border-radius: 999px;
    background: rgba(30,41,59,0.8); overflow: hidden; margin-top: 0.25rem;
}
.ledger-total {
    display: flex; justify-content: space-between; align-items: baseline;
    padding: 0.78rem 0.2rem 0.3rem 0.2rem;
    border-top: 2px solid #F8FAFC;
    border-bottom: 3px double rgba(248,250,252,0.55);
    margin-top: 0.55rem;
}
.cfo-memo {
    background: rgba(11,21,38,0.92);
    border: 1px solid var(--hairline);
    border-top: 3px solid #818CF8;
    border-radius: 14px; padding: 1.15rem 1.3rem;
}

/* Badges & Shared Utilities */
.badge-hyp {
    display: inline-block; font-size: 0.63rem; font-weight: 800;
    letter-spacing: 0.08em; text-transform: uppercase;
    padding: 0.16rem 0.48rem; border-radius: 5px;
    background: rgba(245,158,11,0.14); color: #FDE68A;
    border: 1px solid rgba(245,158,11,0.42);
}
.badge-act {
    display: inline-block; font-size: 0.63rem; font-weight: 800;
    letter-spacing: 0.08em; text-transform: uppercase;
    padding: 0.16rem 0.48rem; border-radius: 5px;
    background: rgba(16,185,129,0.14); color: #6EE7B7;
    border: 1px solid rgba(16,185,129,0.36);
}
.hyp-strip {
    background: rgba(245,158,11,0.11); border: 1px solid rgba(245,158,11,0.38);
    border-radius: 10px; padding: 0.56rem 0.95rem;
    color: #FDE68A; font-size: 0.8rem; margin-bottom: 0.85rem;
}

/* Hotspot & Insights */
.mini-stat { background: rgba(11,21,38,0.94); border: 1px solid var(--hairline); border-radius: 12px; padding: 0.85rem 1rem; height: 100%; }
.mini-stat-label { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.07em; color: var(--text-muted); }
.mini-stat-main { font-size: 0.96rem; font-weight: 700; color: #F8FAFC; margin: 0.25rem 0 0.15rem 0; }
.mini-stat-val { font-family: 'JetBrains Mono', monospace; font-size: 0.88rem; font-weight: 600; }

.insight-card { background: rgba(11,21,38,0.94); border: 1px solid var(--hairline); border-left: 4px solid var(--ic, #38BDF8); border-radius: 12px; padding: 0.95rem 1.1rem; margin-bottom: 0.85rem; height: 100%; }
.insight-badges { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.48rem; }
.insight-badge { font-size: 0.66rem; font-weight: 800; letter-spacing: 0.09em; text-transform: uppercase; padding: 0.18rem 0.52rem; border-radius: 5px; }
.insight-title { font-size: 0.95rem; font-weight: 700; color: #F8FAFC; margin: 0 0 0.38rem 0; }
.insight-ev { font-size: 0.8rem; color: #CBD5E1; background: rgba(16,29,52,0.72); border-radius: 8px; padding: 0.45rem 0.65rem; margin-bottom: 0.45rem; line-height: 1.45; }
.insight-act { font-size: 0.8rem; color: #94A3B8; line-height: 1.45; margin: 0; }

/* Sidebar */
.sb-brand { font-family: 'Space Grotesk', sans-serif; font-size: 1.2rem; font-weight: 700; color: #F8FAFC; margin-bottom: 0.1rem; }
.sb-sub { font-size: 0.74rem; color: #64748B; margin-bottom: 0.85rem; }
.sb-pill { background: rgba(11,21,38,0.95); border: 1px solid var(--hairline); border-radius: 12px; padding: 0.75rem 0.9rem; margin: 0.7rem 0; }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# HELPERS & SESSION STATE
# ---------------------------------------------------------------------------
def ed_head(title: str, kicker: str) -> None:
    st.markdown(
        f'<div class="ed-head"><span class="ed-head-title">{title}</span>'
        f'<span class="ed-head-kicker">{kicker}</span></div>',
        unsafe_allow_html=True,
    )


def render_insight_card(item: dict[str, str]) -> None:
    tone_map = {
        "danger": ("#F43F5E", "rgba(244,63,94,0.16)", "#FDA4AF"),
        "warning": ("#F59E0B", "rgba(245,158,11,0.16)", "#FDE68A"),
        "info": ("#38BDF8", "rgba(56,189,248,0.16)", "#BAE6FD"),
        "success": ("#10B981", "rgba(16,185,129,0.16)", "#A7F3D0"),
    }
    bc, bg, fg = tone_map.get(item["tone"], tone_map["info"])
    ev_type = item.get("evidence_type", "OBSERVED RESULT")
    src_cls = "badge-hyp" if "HYPOTHETICAL" in ev_type else "badge-act"
    st.markdown(
        f"""
        <div class="insight-card" style="--ic:{bc};">
            <div class="insight-badges">
                <span class="insight-badge" style="background:{bg};color:{fg};">{item['priority']}</span>
                <span class="{src_cls}">{ev_type}</span>
            </div>
            <div class="insight-title">{item['title']}</div>
            <div class="insight-ev"><b>Evidence:</b> {item['evidence']}</div>
            <p class="insight-act"><b>Action:</b> {item['action']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _apply_preset(name: str) -> None:
    cfg = SCENARIO_PRESETS[name]
    st.session_state["sim_active_preset"] = name
    st.session_state["sim_store_save"] = int(cfg["store_cost_saving_pct"])
    st.session_state["sim_extra_rider"] = int(cfg["extra_rider_cost"])
    st.session_state["sim_fee_adj"] = int(cfg["delivery_fee_change"])
    st.session_state["sim_demand"] = int(cfg["demand_change_pct"])
    st.session_state["sim_refund_red"] = int(cfg["refund_reduction_pct"])


if "sim_active_preset" not in st.session_state:
    _apply_preset("Balanced Hub")


def _detect_preset() -> str:
    for name, cfg in SCENARIO_PRESETS.items():
        if (
            st.session_state["sim_store_save"] == cfg["store_cost_saving_pct"]
            and st.session_state["sim_extra_rider"] == cfg["extra_rider_cost"]
            and st.session_state["sim_fee_adj"] == cfg["delivery_fee_change"]
            and st.session_state["sim_demand"] == cfg["demand_change_pct"]
            and st.session_state["sim_refund_red"] == cfg["refund_reduction_pct"]
        ):
            return name
    return "Custom"


# ---------------------------------------------------------------------------
# LOAD DATA (READ-ONLY CACHED)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading verified reports...")
def get_reports() -> dict[str, pd.DataFrame]:
    return load_reports()


@st.cache_data(show_spinner="Preparing operational analytics...")
def get_ops() -> dict:
    return load_operational_data()


reports = get_reports()
ops = get_ops()

city_df = reports["city"]
hour_df = reports["hour"]
night_day_df = reports["night_day"]
exp_df = reports["experiment"]
contrib_df = reports["contribution"]
gmv_df = reports["gmv"]

city_hour_df = ops["city_hour"]
city_night_df = ops["city_night"]
exp_econ_df = ops["exp_econ"]
summary = ops["summary"]

all_cities = sorted(city_df["city"].unique().tolist())

# ---------------------------------------------------------------------------
# SIDEBAR — GLOBAL FILTERS & EXPORTS
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="sb-brand">🌙 Zippto Night Owl</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-sub">Enterprise BI · M1–M7 Verified</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown("**Global Filters**")
    selected_city = st.selectbox("Select City", ["All Cities"] + all_cities)
    hour_start = st.selectbox("Starting Hour (IST)", list(range(24)), index=0, format_func=lambda x: f"{x:02d}:00")
    hour_end = st.selectbox("Ending Hour (IST)", list(range(24)), index=23, format_func=lambda x: f"{x:02d}:00")
    st.caption("Night: **00:00 IST inclusive – 04:00 IST exclusive** (buckets `00`, `01`, `02`, `03`).")

    if selected_city == "All Cities":
        sc_margin = float(summary["night_contrib_per_order_post_refund"])
        sc_net_rev = float(summary["night_avg_net_revenue"])
        sc_ref = float(summary["night_refund_rate_pct"])
        sc_ot = float(summary["night_on_time_pct"])
    else:
        cr = city_night_df[city_night_df["city"] == selected_city].iloc[0]
        sc_margin, sc_net_rev = float(cr["adjusted_profit_per_order"]), float(cr["avg_net_revenue"])
        sc_ref, sc_ot = float(cr["refund_rate_pct"]), float(cr["on_time_rate"])

    health = compute_night_health_score(sc_margin, sc_net_rev, sc_ref, sc_ot, selected_city)
    st.markdown(
        f"""
        <div class="sb-pill">
            <div style="font-size:0.65rem;font-weight:700;letter-spacing:0.08em;color:#64748B;text-transform:uppercase;">
                Night Health · {selected_city}
            </div>
            <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:0.2rem;">
                <span class="mono" style="font-size:1.45rem;font-weight:700;color:#F8FAFC;">{health.total_score:.1f}</span>
                <span style="font-size:0.78rem;font-weight:700;color:{health.status_color};">● {health.status}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("**Source Reports**")
    st.download_button("City Profitability (CSV)", city_df.to_csv(index=False).encode(), "city_wise_final.csv", "text/csv", width="stretch")
    st.download_button("Night Contribution (CSV)", contrib_df.to_csv(index=False).encode(), "m3_q7_night_contribution_by_city.csv", "text/csv", width="stretch")
    st.download_button("M4 Experiment Results (CSV)", exp_df.to_csv(index=False).encode(), "m4_experiment_results.csv", "text/csv", width="stretch")
    st.divider()
    st.caption(f"Data: `{summary['date_min']}` → `{summary['date_max']}`  \nNight launch: `{summary['launch_date']}`")

# ---------------------------------------------------------------------------
# APPLY GLOBAL FILTERS & STRICTLY CITY-SCOPED METRICS
# ---------------------------------------------------------------------------
if hour_start > hour_end:
    st.warning("Starting hour cannot be greater than ending hour. Please adjust the sidebar filters.")
    hour_filtered = hour_df.iloc[0:0].copy()
    city_hour_filtered = city_hour_df.iloc[0:0].copy()
else:
    hour_filtered = hour_df[(hour_df["order_hour"] >= hour_start) & (hour_df["order_hour"] <= hour_end)].copy()
    city_hour_filtered = city_hour_df[(city_hour_df["order_hour"] >= hour_start) & (city_hour_df["order_hour"] <= hour_end)].copy()

if selected_city == "All Cities":
    city_filtered = city_df.copy()
    contrib_filtered = contrib_df.copy()
    city_night_filtered = city_night_df.copy()
    hour_chart_df = hour_filtered.copy()
else:
    city_filtered = city_df[city_df["city"] == selected_city].copy()
    contrib_filtered = contrib_df[contrib_df["city"] == selected_city].copy()
    city_night_filtered = city_night_df[city_night_df["city"] == selected_city].copy()
    city_hour_filtered = city_hour_filtered[city_hour_filtered["city"] == selected_city].copy()
    if city_hour_filtered.empty:
        hour_chart_df = hour_df.iloc[0:0].copy()
    else:
        hour_chart_df = (
            city_hour_filtered.groupby("order_hour", as_index=False)
            .agg(total_orders=("orders", "sum"), total_profit=("total_profit", "sum"))
        )
        hour_chart_df["avg_profit"] = hour_chart_df["total_profit"] / hour_chart_df["total_orders"]

scoped = get_scoped_metrics(ops, reports, selected_city)
scoped_nd_df = scoped["night_day_df"]
scoped_exp_df = scoped["exp_df"]
scoped_exp_econ_df = scoped["exp_econ_df"]

total_orders = scoped["total_orders"]
day_profit = scoped["day_profit"]
night_profit = scoped["night_profit"]
day_avg_profit_adj = scoped["day_avg_profit_adj"]
night_avg_profit_adj = scoped["night_avg_profit_adj"]
total_profit = scoped["total_profit"]
avg_profit_overall = scoped["avg_profit_per_order"]
night_margin_m3 = scoped["night_margin_m3"]
night_orders = scoped["night_orders"]
night_order_share_pct = scoped["night_order_share_pct"]
night_var_contrib_po = scoped["night_variable_contrib_per_order"]
night_fixed_cost_total = scoped["night_fixed_store_cost_total"]
day_avg_gmv = scoped["day_avg_gmv"]
night_avg_gmv = scoped["night_avg_gmv"]
day_on_time_pct = scoped["day_on_time_pct"]
night_on_time_pct = scoped["night_on_time_pct"]
day_refund_rate_pct = scoped["day_refund_rate_pct"]
night_refund_rate_pct = scoped["night_refund_rate_pct"]
day_avg_rider_cost = scoped["day_avg_rider_cost"]
night_avg_rider_cost = scoped["night_avg_rider_cost"]
control_rate = scoped["control_rate"]
free_rate = scoped["free_rate"]
lift = scoped["lift_pct"]
selected_window_label = format_hour_window(hour_start, hour_end)

if st.session_state.get("_last_global_city") != selected_city:
    st.session_state["sim_city_scope"] = selected_city
    st.session_state["_last_global_city"] = selected_city

# ---------------------------------------------------------------------------
# UNIFIED 5-TAB TOP NAVIGATION (ALWAYS VISIBLE BELOW STREAMLIT HEADER)
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="top-nav-label">Zippto Night Owl · Navigate Sections</div>',
    unsafe_allow_html=True,
)
tab_exec, tab_sim, tab_bridge, tab_hotspot, tab_insights = st.tabs(
    [
        "Executive Command Center",
        "Shared Night Hub Simulator",
        "Profit Bridge",
        "Night Hotspot Explorer",
        "Experiment & AI Insights",
    ],
    key="main_nav_tabs",
)

# ===========================================================================
# SECTION 1: EXECUTIVE COMMAND CENTER — EDITORIAL STORY & ASYMMETRIC BENTO
# ===========================================================================
with tab_exec:
    # --- A. SPLIT-CANVAS FULL-WIDTH EXECUTIVE MASTHEAD ---
    mh_left, mh_right = st.columns([2.35, 1.0])
    with mh_left:
        st.markdown(
            f"""
            <div class="masthead-wrap" style="min-height:228px;">
                <div class="mh-eyebrow">Zippto Executive Analytics Command Center · M1–M7 Verified</div>
                <h1 class="mh-title">ZIPPTO NIGHT OWL</h1>
                <div class="mh-sub">From Data to Decisions</div>
                <div class="mh-thesis">
                    <b>Are late-night orders creating value or destroying profitability?</b><br>
                    <span style="color:#CBD5E1;font-size:0.9rem;">
                        Strong demand. Strong on-time SLA. Unprofitable current night model — losing
                        <b class="mono t-neg">{format_inr_exact(night_profit, 2)}</b> after fixed night-store costs and refunds.
                    </span>
                </div>
                <div class="mh-meta">
                    <span class="chip chip-cyan">📍 {selected_city}</span>
                    <span class="chip chip-cyan">🕒 Filter: {selected_window_label}</span>
                    <span class="chip chip-cyan">🌙 Night: 00:00–04:00 IST (excl.)</span>
                    <span class="chip chip-am">🧪 Free Delivery Order Lift: +{lift:.2f}% (Activity Only)</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with mh_right:
        st.markdown(
            f"""
            <div class="masthead-wrap" style="padding:1.05rem 1.2rem 0.65rem 1.2rem;min-height:228px;text-align:center;">
                <div style="font-size:0.68rem;font-weight:800;letter-spacing:0.13em;text-transform:uppercase;color:#94A3B8;">
                    Night Health Score · {selected_city}
                </div>
                <div style="font-size:0.86rem;font-weight:800;color:{health.status_color};margin-top:0.18rem;">
                    ● {health.status.upper()} &nbsp;({health.total_score:.1f} / 100)
                </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(make_masthead_health_ring(health), width="stretch", theme=None)
        st.markdown("</div>", unsafe_allow_html=True)

    # --- B. 3-ACT VISUAL PROFITABILITY STORY STRIP ---
    night_drag_pct = abs(night_profit) / day_profit * 100.0 if day_profit > 0 else 0.0
    st.markdown(
        f"""
        <div class="story-strip">
            <div class="story-act">
                <div class="story-act-num">Act 1 · Verified Scale &amp; Demand ({selected_city})</div>
                <div class="story-big">{total_orders:,}</div>
                <div class="story-detail">
                    Cleaned delivered orders (avg profit <b class="mono">{format_inr_exact(avg_profit_overall, 2)}/ord</b>).<br>
                    Night share post-launch: <b class="mono t-cyan">{night_order_share_pct:.2f}%</b> ({night_orders:,} orders)<br>
                    Free delivery lift: <b class="mono t-warn">+{lift:.2f}%</b> <span class="t-muted">(activity only)</span>
                </div>
            </div>
            <div class="story-arrow">→</div>
            <div class="story-act">
                <div class="story-act-num">Act 2 · The Fixed-Cost Squeeze</div>
                <div class="story-big t-neg">{format_inr_exact(night_margin_m3, 2)}<span style="font-size:0.95rem;color:#94A3B8;">/ord</span></div>
                <div class="story-detail">
                    <b>Night Contribution Margin</b> (M3 pre-refund) after {format_inr_compact(night_fixed_cost_total)} fixed store cost.<br>
                    Before fixed cost: <b class="mono t-pos">+{format_inr_exact(night_var_contrib_po, 2)}/ord</b> &nbsp;|&nbsp;
                    After refunds: <b class="mono t-neg">{format_inr_exact(night_avg_profit_adj, 2)}/ord</b>
                </div>
            </div>
            <div class="story-arrow">→</div>
            <div class="story-act">
                <div class="story-act-num">Act 3 · Day vs. Night Bottom Line</div>
                <div style="display:flex;justify-content:space-between;align-items:baseline;gap:0.5rem;">
                    <span class="mono t-pos" style="font-size:1.12rem;font-weight:700;">{format_inr_exact(day_profit, 2)}</span>
                    <span class="mono t-neg" style="font-size:1.02rem;font-weight:700;">{format_inr_exact(night_profit, 2)}</span>
                </div>
                <div class="ratio-bar">
                    <div style="width:{max(0.0, 100 - night_drag_pct):.1f}%;background:linear-gradient(90deg,#10B981,#34D399);"></div>
                    <div style="width:{min(100.0, night_drag_pct):.1f}%;background:#F43F5E;"></div>
                </div>
                <div class="story-detail">
                    <b>Actual Refund-Adjusted Profit:</b> Night erodes <b class="mono t-neg">{night_drag_pct:.2f}%</b> of Day profit.<br>
                    Combined net profit: <b class="mono" style="color:#F8FAFC;">{format_inr_exact(total_profit, 2)}</b>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Single-Bar Weighted Health Composition Meter (exact unchanged formula)
    m_pct, r_pct, o_pct = health.margin_weighted_pts, health.refund_weighted_pts, health.on_time_weighted_pts
    gap_total = max(0.0, 100.0 - health.total_score)
    st.markdown(
        f"""
        <div class="health-meter-wrap">
            <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:0.5rem;">
                <span style="font-size:0.73rem;font-weight:800;letter-spacing:0.1em;text-transform:uppercase;color:#CBD5E1;">
                    Health Score Composition ({selected_city}) — Unchanged Formula
                </span>
                <span class="mono" style="font-size:0.86rem;color:{health.status_color};font-weight:700;">
                    {m_pct:.1f} + {r_pct:.1f} + {o_pct:.1f} = {health.total_score:.1f} / 100 ({health.status})
                </span>
            </div>
            <div class="meter-track">
                <div style="width:{m_pct:.1f}%;background:#F43F5E;" title="Margin"></div>
                <div style="width:{r_pct:.1f}%;background:#F59E0B;" title="Refunds"></div>
                <div style="width:{o_pct:.1f}%;background:#10B981;" title="On-Time SLA"></div>
                <div style="width:{gap_total:.1f}%;background:rgba(15,23,42,0.75);"></div>
            </div>
            <div class="meter-legend">
                <span><span style="color:#F43F5E;">■</span> Margin (50% wt): <b>{m_pct:.1f}/50.0 pts</b> ({format_inr_exact(health.margin_per_order, 2)}/ord)</span>
                <span><span style="color:#F59E0B;">■</span> Refund Rate (25% wt): <b>{r_pct:.1f}/25.0 pts</b> ({health.refund_rate_pct:.2f}% GMV)</span>
                <span><span style="color:#10B981;">■</span> On-Time SLA (25% wt): <b>{o_pct:.1f}/25.0 pts</b> ({health.on_time_pct:.2f}%)</span>
                <span style="color:#94A3B8;">Gap to Watchlist (55): <b class="mono">+{health.points_to_watchlist:.1f} pts</b></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Why is the Health Score At Risk / Critical & how to improve it?"):
        st.markdown(
            f"""
- **Formula (unchanged):**
  - Margin (50% wt): `clamp((margin + 60) / 120 × 100)` → `{health.margin_score:.1f} × 0.50 = {m_pct:.1f} pts`
  - Refund Rate (25% wt): `clamp((5.0 − refund_rate_pct) / 4.5 × 100)` → `{health.refund_score:.1f} × 0.25 = {r_pct:.1f} pts`
  - On-Time Delivery (25% wt): `clamp((on_time_pct − 50) / 45 × 100)` → `{health.on_time_score:.1f} × 0.25 = {o_pct:.1f} pts`
- **Actionable sensitivities:** Every **`+₹12/order`** margin gain adds **`+5.0 pts`**; every **`−0.45 pp`** refund cut adds **`+2.5 pts`**; every **`+4.5 pp`** on-time gain adds **`+2.5 pts`**.
- **Diagnostic bands:** `75–100` Healthy · `55–74` Watchlist · `40–54` At Risk · `<40` Critical *(analytical benchmarks, not historical targets).*
            """
        )

    # --- C. DEDICATED DAY VS NIGHT FACE-OFF ARENA ---
    ed_head("Day vs. Night Face-Off", f"{selected_city} · 04:00–24:00 IST (excl.) vs. 00:00–04:00 IST (excl.) · Actual Verified Metrics")
    dv_l, dv_r = st.columns([1.28, 1.0])
    with dv_l:
        st.plotly_chart(
            make_day_night_dumbbell(
                day_avg_profit=day_avg_profit_adj, night_avg_profit=night_avg_profit_adj,
                day_avg_gmv=day_avg_gmv, night_avg_gmv=night_avg_gmv,
                day_on_time=day_on_time_pct, night_on_time=night_on_time_pct,
                day_refund=day_refund_rate_pct, night_refund=night_refund_rate_pct,
                day_rider_cost=day_avg_rider_cost, night_rider_cost=night_avg_rider_cost,
            ),
            width="stretch", theme=None,
        )
    with dv_r:
        st.plotly_chart(make_day_vs_night_chart(scoped_nd_df), width="stretch", theme=None)
        st.markdown(
            f"""
            <div style="background:rgba(11,21,38,0.88);border:1px solid var(--hairline);border-radius:12px;padding:0.82rem 1.05rem;font-size:0.8rem;color:#CBD5E1;line-height:1.5;">
                <b style="color:#F8FAFC;">Takeaway ({selected_city}):</b> Night wins on operational speed
                (<b class="t-pos">+{night_on_time_pct - day_on_time_pct:.2f} pp</b> on-time),
                but smaller baskets (<b class="t-cyan">{format_inr_exact(night_avg_gmv, 2)}</b> vs. {format_inr_exact(day_avg_gmv, 2)}),
                higher rider payouts (<b class="t-neg">₹{night_avg_rider_cost:.2f}</b> vs. ₹{day_avg_rider_cost:.2f}),
                higher refunds (<b class="t-warn">+{night_refund_rate_pct - day_refund_rate_pct:.2f} pp</b>),
                and fixed night-store overhead drive the loss.
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- D. INTERACTIVE CITY PERFORMANCE STUDIO ---
    ed_head("Interactive City Performance Studio", "Click any city to inspect its night unit-economics funnel")
    city_lens = st.radio(
        "City Spotlight Lens",
        ["All Cities"] + all_cities,
        index=0 if selected_city == "All Cities" else (["All Cities"] + all_cities).index(selected_city),
        horizontal=True,
    )
    cs_l, cs_r = st.columns([1.35, 1.0])
    with cs_l:
        st.plotly_chart(make_city_quadrant_chart(city_night_df, city_lens), width="stretch", theme=None)
    with cs_r:
        focus_name = "Hyderabad" if city_lens == "All Cities" else city_lens
        fc = city_night_df[city_night_df["city"] == focus_name].iloc[0]
        fc_m3 = contrib_df[contrib_df["city"] == focus_name].iloc[0]
        is_hyd = focus_name == "Hyderabad"
        st.markdown(
            f"""
            <div class="city-funnel" style="border-top:3px solid {'#F43F5E' if is_hyd else '#38BDF8'};">
                <div style="font-size:0.68rem;font-weight:800;letter-spacing:0.12em;text-transform:uppercase;color:{'#FDA4AF' if is_hyd else '#38BDF8'};">
                    {'⚠ Most Negative Night City' if is_hyd else 'City Night Spotlight'} · {focus_name}
                </div>
                <div class="display" style="font-size:1.45rem;font-weight:700;color:#F8FAFC;margin:0.15rem 0 0.65rem 0;">
                    {int(fc['night_orders']):,} night orders <span style="font-size:0.85rem;color:#94A3B8;">({fc['avg_orders_per_store_night']:.1f}/store-night)</span>
                </div>
                <div class="funnel-row"><span style="color:#94A3B8;">Variable Contribution (pre-fixed)</span><span class="mono t-pos">+{format_inr_exact(fc['variable_contribution'], 2)}</span></div>
                <div class="funnel-row"><span style="color:#94A3B8;">− Fixed Night-Store Cost (4 stores)</span><span class="mono t-warn">−{format_inr_exact(fc['fixed_store_cost'], 2)}</span></div>
                <div class="funnel-row"><span style="color:#94A3B8;">= M3 Pre-Refund Contribution</span><span class="mono t-neg">{format_inr_exact(fc_m3['total_contribution'], 2)} ({format_inr_exact(fc_m3['contribution_per_order'], 2)}/ord)</span></div>
                <div class="funnel-row"><span style="color:#94A3B8;">− Refund Revenue Impact</span><span class="mono t-neg">{format_inr_exact(fc['refund_revenue_impact'], 2)} ({fc['refund_rate_pct']:.2f}%)</span></div>
                <div class="funnel-row"><span style="color:#F8FAFC;font-weight:700;">= Refund-Adjusted Night Profit</span><span class="mono t-neg" style="font-weight:700;">{format_inr_exact(fc['adjusted_profit'], 2)} ({format_inr_exact(fc['adjusted_profit_per_order'], 2)}/ord)</span></div>
                <div style="margin-top:0.62rem;font-size:0.78rem;color:#94A3B8;">
                    On-time SLA: <b class="t-pos">{fc['on_time_rate']:.2f}%</b> &nbsp;|&nbsp; Avg GMV: <b>{format_inr_exact(fc['avg_gmv'], 2)}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.plotly_chart(make_hourly_profit_chart(hour_chart_df), width="stretch", theme=None)

    with st.expander("Explore Full City Contribution & Overall Profitability Charts / Tables"):
        st.plotly_chart(make_night_contribution_chart(contrib_filtered), width="stretch", theme=None)
        t1, t2 = st.columns(2)
        with t1:
            st.markdown("**Overall City Profitability (`city_wise_final.csv`)**")
            st.dataframe(city_filtered.style.format({"total_orders": "{:,.0f}", "total_profit": "₹{:,.2f}", "avg_profit": "₹{:,.2f}"}), width="stretch", hide_index=True)
        with t2:
            st.markdown("**Night Contribution (`m3_q7_night_contribution_by_city.csv`)**")
            st.dataframe(contrib_filtered.style.format({"night_orders": "{:,.0f}", "variable_contribution": "₹{:,.2f}", "fixed_store_cost": "₹{:,.2f}", "total_contribution": "₹{:,.2f}", "contribution_per_order": "₹{:,.2f}"}), width="stretch", hide_index=True)

    # --- E. BOARDROOM DECISION STAGE (3-PHASE TIMELINE) ---
    st.markdown(
        f"""
        <div class="board-stage">
            <div class="board-kicker">Boardroom Resolution · Executive Recommendation ({selected_city})</div>
            <h2 class="board-headline">Improve night-time unit economics before large-scale expansion.</h2>
            <p style="font-size:0.9rem;color:#CBD5E1;max-width:980px;line-height:1.55;margin:0;">
                Night demand is validated (<b>{night_orders:,}</b> orders, <b>{night_on_time_pct:.2f}%</b> on-time SLA),
                yet current operations lose <b>{format_inr_exact(night_profit, 2)}</b> and the <b>+{lift:.2f}%</b> free-delivery lift did
                <b>not</b> prove profitability. Execute a controlled Shared Night Hub pilot before committing expansion capital.
            </p>
            <div class="timeline-grid">
                <div>
                    <div class="tl-step-tag" style="color:#F59E0B;">Phase 1 · Isolate &amp; Audit</div>
                    <div class="tl-step-title">Fix Leakage First</div>
                    <div class="tl-step-body">Audit Hyderabad &amp; Gurugram night SKU stockouts and packing QA to close the <b>+{night_refund_rate_pct - day_refund_rate_pct:.2f} pp</b> refund gap while pausing blanket free delivery.</div>
                </div>
                <div>
                    <div class="tl-step-tag" style="color:#38BDF8;">Phase 2 · 1-City Hub Pilot</div>
                    <div class="tl-step-title">Consolidate Low-Density Stores</div>
                    <div class="tl-step-body">Test a time-boxed Shared Night Fulfilment Hub pilot (e.g., 4 → 2 hubs in Hyderabad or Gurugram) while ring-fencing the <b>{format_inr_exact(day_profit, 2)}</b> day core.</div>
                </div>
                <div>
                    <div class="tl-step-tag" style="color:#10B981;">Phase 3 · Go / No-Go Gate</div>
                    <div class="tl-step-title">Validate Real Unit Economics</div>
                    <div class="tl-step-body">Scale only if actual pilot data confirms margin moving toward ≥ ₹0/ord, rider cost below break-even ceiling, on-time SLA held near 80%, and repeat demand intact.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ===========================================================================
# SECTION 2: SHARED NIGHT HUB SIMULATOR — PRODUCT WORKBENCH COCKPIT
# ===========================================================================
with tab_sim:
    st.markdown(
        """
        <div class="hyp-strip">
            ⚠️ <b>INTERACTIVE HYPOTHETICAL WORKBENCH:</b> All simulated profit outcomes below are <b>HYPOTHETICAL</b>
            planning estimates layered over the verified post-launch baseline (28 Sep – 22 Nov 2026). Adjust any lever to update
            the Break-Even Explorer and the <b>📈 Profit Bridge</b> tab live.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Top Compact Scenario Blueprint Strip
    active_match = _detect_preset()
    bp_cols = st.columns(3)
    for col, (sc_name, cfg) in zip(bp_cols, SCENARIO_PRESETS.items()):
        is_active = active_match == sc_name
        acc = cfg["accent"]
        cls = "wb-blueprint wb-blueprint-active" if is_active else "wb-blueprint"
        with col:
            st.markdown(
                f"""
                <div class="{cls}" style="--bp-col:{acc};">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="font-size:0.95rem;font-weight:800;color:#F8FAFC;">{sc_name}</span>
                        <span style="font-size:0.62rem;font-weight:800;letter-spacing:0.08em;color:{acc};">{cfg['tag']}</span>
                    </div>
                    <div class="mono" style="font-size:0.72rem;color:#94A3B8;margin-top:0.28rem;">
                        Store −{cfg['store_cost_saving_pct']}% · Rider +₹{cfg['extra_rider_cost']} · Fee {cfg['delivery_fee_change']:+d}₹ · Demand {cfg['demand_change_pct']:+d}% · Ref −{cfg['refund_reduction_pct']}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.button(
                f"{'● Active Blueprint' if is_active else 'Load ' + sc_name}",
                key=f"btn_preset_{sc_name}",
                on_click=_apply_preset, args=(sc_name,),
                width="stretch",
                type="primary" if is_active else "secondary",
            )

    # TRUE SPLIT WORKBENCH: 38% Dedicated Assumptions Console | 62% Live Output Theatre
    wb_left, wb_right = st.columns([0.92, 1.55], gap="large")
    with wb_left:
        st.markdown('<div class="wb-console">', unsafe_allow_html=True)
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.2rem;">'
            '<span class="display" style="font-size:1.08rem;font-weight:700;color:#F8FAFC;">Assumptions Console</span>'
            '<span class="badge-hyp">HYPOTHETICAL</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="wb-group-label">1 · Scope &amp; Footprint</div>', unsafe_allow_html=True)
        sim_city = st.selectbox("Simulation City Scope", ["All Cities"] + all_cities, key="sim_city_scope")
        store_saving_pct = st.slider("Store Cost Savings (%)", 0, 75, step=5, key="sim_store_save", help="50% ≈ 4 → 2 shared hubs per city.")

        st.markdown('<div class="wb-group-label">2 · Cost &amp; Pricing Levers</div>', unsafe_allow_html=True)
        extra_rider_cost = st.slider("Additional Rider Cost / Order (₹)", 0, 30, step=1, key="sim_extra_rider")
        delivery_fee_change = st.slider("Delivery Fee / Cost Change (₹/ord)", -15, 25, step=1, key="sim_fee_adj")

        st.markdown('<div class="wb-group-label">3 · Operational Sensitivities</div>', unsafe_allow_html=True)
        demand_change_pct = st.slider("Assumed Demand Change (%)", -30, 25, step=1, key="sim_demand")
        refund_reduction_pct = st.slider("Assumed Refund Reduction (%)", 0, 50, step=5, key="sim_refund_red")

        st.button("↺ Reset to Balanced Hub", on_click=_apply_preset, args=("Balanced Hub",), width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # Compute live simulation & sensitivity curve
    sim = simulate_shared_night_hub(
        city_night_df, sim_city,
        float(store_saving_pct), float(extra_rider_cost),
        float(delivery_fee_change), float(demand_change_pct),
        float(refund_reduction_pct),
    )
    sens_df = build_sensitivity_curve(
        city_night_df, sim_city,
        float(extra_rider_cost), float(delivery_fee_change),
        float(demand_change_pct), float(refund_reduction_pct),
    )
    active_match = _detect_preset()
    active_label = f"{active_match}*" if active_match != "Custom" else "Custom Selection*"

    with wb_right:
        est_cls = "t-pos" if sim["estimated_profit"] >= 0 else "t-neg"
        delta_cls = "t-pos" if sim["profit_delta"] >= 0 else "t-neg"
        be_pct = sim["breakeven_store_saving_pct"]
        rider_cap = max(0.0, sim["max_extra_rider_cost"])

        st.markdown(
            f"""
            <div class="wb-theatre">
                <div class="wb-hero-row">
                    <div>
                        <span class="badge-act">ACTUAL BASELINE · {sim_city}</span>
                        <div class="wb-hero-num t-neg" style="font-size:1.5rem;margin-top:0.2rem;">{format_inr_exact(sim['baseline_profit'], 2)}</div>
                    </div>
                    <div style="font-size:1.6rem;color:#475569;font-weight:700;">➔</div>
                    <div>
                        <span class="badge-hyp">EST. SHARED HUB PROFIT* · {active_label.replace('*','')}</span>
                        <div class="wb-hero-num {est_cls}" style="margin-top:0.2rem;">{format_inr_exact(sim['estimated_profit'], 2)}</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:0.68rem;font-weight:700;letter-spacing:0.08em;color:#64748B;text-transform:uppercase;">Est. Improvement*</div>
                        <div class="mono {delta_cls}" style="font-size:1.25rem;font-weight:700;">{format_inr_exact(sim['profit_delta'], 2, show_plus=True)}</div>
                        <div style="font-size:0.72rem;color:#94A3B8;">Break-even save: <b>{be_pct:.1f}%</b> · Max rider: <b>₹{rider_cap:.2f}</b></div>
                    </div>
                </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(make_hub_bullet_gauge(sim["baseline_profit"], sim["estimated_profit"]), width="stretch", theme=None)
        st.plotly_chart(
            make_breakeven_sensitivity_chart(sens_df, float(store_saving_pct), sim["estimated_profit"], be_pct),
            width="stretch", theme=None,
        )

        if sim["estimated_profit"] >= 0 and sim["profit_delta"] > 0:
            v_col, v_head = "#10B981", "Turns Profitable (Hypothetical)"
            v_msg = (
                f"Profit shifts by <b>{format_inr_exact(sim['profit_delta'], 2, show_plus=True)}</b> above actual baseline. "
                f"Buffer above break-even is <b>{max(0.0, store_saving_pct - be_pct):.1f} pp</b> of store savings — validate real rider distance cost in a pilot."
            )
        elif sim["profit_delta"] > 0:
            v_col, v_head = "#F59E0B", "Narrows Loss — Still Negative (Hypothetical)"
            v_msg = (
                f"Losses shrink by <b>{format_inr_exact(sim['profit_delta'], 2, show_plus=True)}</b>, but break-even requires "
                f"<b>{max(0.0, be_pct):.1f}%</b> store savings (or stronger fee/refund levers)."
            )
        else:
            v_col, v_head = "#F43F5E", "Worsens Profitability (Hypothetical)"
            v_msg = (
                f"Additional rider cost, fee discounts, or demand loss outweigh savings by "
                f"<b>{format_inr_exact(abs(sim['profit_delta']), 2)}</b>. Do not deploy these parameters."
            )

        st.markdown(
            f'<div class="wb-verdict" style="--vd-col:{v_col};"><b>{v_head}:</b> {v_msg}</div></div>',
            unsafe_allow_html=True,
        )

    # Bottom Full-Width Comparison Arena
    ed_head("Scenario & City Impact Arena", "Actual baseline vs. Conservative*, Balanced*, Optimized*, and Active*")
    comp_df = build_scenario_comparison(city_night_df, sim_city, sim, active_label=active_label)
    ba_l, ba_r = st.columns(2)
    with ba_l:
        st.plotly_chart(make_scenario_race_chart(comp_df), width="stretch", theme=None)
    with ba_r:
        st.plotly_chart(make_city_impact_delta_chart(sim["city_breakdown"]), width="stretch", theme=None)


# ===========================================================================
# SECTION 3: PROFIT BRIDGE — BOARDROOM CFO FINANCIAL STATEMENT
# ===========================================================================
with tab_bridge:
    st.markdown(
        f"""
        <div class="cfo-sheet-head">
            <div>
                <div style="font-size:0.68rem;font-weight:800;letter-spacing:0.14em;text-transform:uppercase;color:#38BDF8;margin-bottom:0.25rem;">
                    CFO Financial Statement · Night P&amp;L Reconciliation ({sim_city})
                </div>
                <h2 class="cfo-title">Night Profit Bridge</h2>
                <div style="font-size:0.84rem;color:#94A3B8;margin-top:0.15rem;">
                    Actual refund-adjusted baseline (00:00–04:00 IST, excl.) → Hypothetical Shared Night Hub estimate* (<b>{active_label.replace('*','')}</b>)
                </div>
            </div>
            <div class="cfo-seal">
                <div class="cfo-seal-item">
                    <div class="cfo-seal-lbl">Verified Actual</div>
                    <div class="t-neg" style="font-size:1.15rem;font-weight:700;">{format_inr_exact(sim['baseline_profit'], 2)}</div>
                </div>
                <div style="color:#475569;font-size:1.25rem;">→</div>
                <div class="cfo-seal-item">
                    <div class="cfo-seal-lbl">Net Delta*</div>
                    <div class="{'t-pos' if sim['profit_delta'] >= 0 else 't-neg'}" style="font-size:1.15rem;font-weight:700;">{format_inr_exact(sim['profit_delta'], 2, show_plus=True)}</div>
                </div>
                <div style="color:#475569;font-size:1.25rem;">=</div>
                <div class="cfo-seal-item">
                    <div class="cfo-seal-lbl">Est. Outcome*</div>
                    <div class="{'t-pos' if sim['estimated_profit'] >= 0 else 't-neg'}" style="font-size:1.22rem;font-weight:700;">{format_inr_exact(sim['estimated_profit'], 2)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Inline Scenario Toggle Strip
    tog_cols = st.columns([1.0, 1.0, 1.0, 1.6])
    for col, sc_name in zip(tog_cols[:3], SCENARIO_PRESETS.keys()):
        with col:
            st.button(
                f"{'● ' if active_match == sc_name else ''}{sc_name}",
                key=f"pb_preset_{sc_name}",
                on_click=_apply_preset, args=(sc_name,),
                width="stretch",
                type="primary" if active_match == sc_name else "secondary",
            )
    with tog_cols[3]:
        st.caption(
            f"Levers: Store **−{store_saving_pct}%** | Rider **+₹{extra_rider_cost}** | Fee **{delivery_fee_change:+d}₹** | "
            f"Demand **{demand_change_pct:+d}%** | Refunds **−{refund_reduction_pct}%**"
        )

    # CENTERPIECE WATERFALL
    st.markdown('<div class="cfo-canvas">', unsafe_allow_html=True)
    st.plotly_chart(make_cfo_profit_bridge(sim), width="stretch", theme=None)
    st.markdown("</div>", unsafe_allow_html=True)

    # TWO-COLUMN FINANCIAL BREAKDOWN: Hairline Drivers Ledger | CFO Decision Brief
    fb_l, fb_r = st.columns([1.38, 1.0], gap="large")
    drivers = [
        ("Store Cost Savings*", sim["store_cost_savings"], f"−{store_saving_pct}% of {format_inr_exact(sim['baseline_fixed_cost'], 0)} fixed cost"),
        ("Additional Rider Costs*", sim["additional_rider_cost"], f"+₹{extra_rider_cost}/ord across {int(round(sim['estimated_orders'])):,} est. orders"),
        ("Delivery Fee / Cost Impact*", sim["delivery_fee_impact"], f"{delivery_fee_change:+d} ₹/ord net delivery fee change"),
        ("Demand Volume Effect*", sim["demand_volume_impact"], f"{demand_change_pct:+d}% assumed volume sensitivity"),
        ("Refund Reduction Savings*", sim["refund_savings"], f"−{refund_reduction_pct}% relative reduction in refund loss"),
    ]
    fav = [(n, v, d) for n, v, d in drivers if v > 0]
    unfav = [(n, v, d) for n, v, d in drivers if v < 0]
    neutral = [(n, v, d) for n, v, d in drivers if v == 0]
    max_abs = max((abs(v) for _, v, _ in drivers), default=1.0) or 1.0

    def _render_ledger_rows(items: list[tuple[str, float, str]], color: str, sign_cls: str) -> str:
        html = ""
        for name, val, desc in items:
            pct = min(100.0, abs(val) / max_abs * 100.0)
            per_ord = val / sim["estimated_orders"] if sim["estimated_orders"] > 0 else 0.0
            html += (
                f'<div class="ledger-row">'
                f'<div><div style="font-size:0.86rem;font-weight:700;color:#F8FAFC;">{name}</div>'
                f'<div style="font-size:0.73rem;color:#64748B;">{desc}</div></div>'
                f'<div><div class="ledger-bar-bg"><div style="width:{pct:.1f}%;height:100%;background:{color};border-radius:999px;"></div></div></div>'
                f'<div style="text-align:right;"><div class="mono {sign_cls}" style="font-size:0.86rem;font-weight:700;">{format_inr_exact(val, 2, show_plus=True)}</div>'
                f'<div class="mono" style="font-size:0.69rem;color:#64748B;">{format_inr_exact(per_ord, 2, show_plus=True)}/ord</div></div>'
                f'</div>'
            )
        return html

    with fb_l:
        html_ledger = (
            f'<div class="ledger-section-title" style="color:#34D399;">▲ Favourable Value Drivers (Hypothetical*)</div>'
            + (_render_ledger_rows(fav, "#10B981", "t-pos") if fav else '<div style="font-size:0.8rem;color:#64748B;padding:0.4rem 0;">None active under current sliders.</div>')
            + f'<div class="ledger-section-title" style="color:#FB7185;margin-top:0.85rem;">▼ Unfavourable Cost Drags (Hypothetical*)</div>'
            + (_render_ledger_rows(unfav, "#F43F5E", "t-neg") if unfav else '<div style="font-size:0.8rem;color:#64748B;padding:0.4rem 0;">None active under current sliders.</div>')
        )
        if neutral:
            html_ledger += (
                f'<div class="ledger-section-title" style="color:#64748B;margin-top:0.85rem;">— Zero / Neutral Levers</div>'
                + _render_ledger_rows(neutral, "#475569", "t-muted")
            )
        html_ledger += (
            f'<div class="ledger-total">'
            f'<div><div style="font-size:0.9rem;font-weight:800;color:#F8FAFC;">Final Hypothetical Shared Hub Profit*</div>'
            f'<div style="font-size:0.72rem;color:#94A3B8;">Baseline {format_inr_exact(sim["baseline_profit"], 2)} + Net Delta* {format_inr_exact(sim["profit_delta"], 2, show_plus=True)}</div></div>'
            f'<div class="mono {"t-pos" if sim["estimated_profit"] >= 0 else "t-neg"}" style="font-size:1.25rem;font-weight:700;">{format_inr_exact(sim["estimated_profit"], 2)}</div>'
            f'</div>'
        )
        st.markdown(html_ledger, unsafe_allow_html=True)

    with fb_r:
        top_pos = max(fav, key=lambda x: x[1]) if fav else None
        top_neg = min(unfav, key=lambda x: x[1]) if unfav else None
        st.markdown(
            f"""
            <div class="cfo-memo">
                <div style="font-size:0.68rem;font-weight:800;letter-spacing:0.13em;text-transform:uppercase;color:#A5B4FC;margin-bottom:0.35rem;">
                    CFO Decision Interpretation Brief
                </div>
                <div class="display" style="font-size:1.22rem;font-weight:700;color:{'#34D399' if sim['estimated_profit'] >= 0 else '#FBBF24'};margin-bottom:0.55rem;">
                    {'Scenario Reaches Estimated Profitability*' if sim['estimated_profit'] >= 0 else 'Scenario Remains Below Break-Even*'}
                </div>
                <p style="font-size:0.83rem;color:#CBD5E1;line-height:1.54;margin:0 0 0.65rem 0;">
                    Starting from verified night profit of <b>{format_inr_exact(sim['baseline_profit'], 2)}</b>, the active
                    <b>{active_label.replace('*','')}</b> assumptions produce a hypothetical net profit of
                    <b>{format_inr_exact(sim['estimated_profit'], 2)}</b> ({format_inr_exact(sim['estimated_profit_per_order'], 2)}/order).
                </p>
                <div style="font-size:0.8rem;color:#CBD5E1;line-height:1.58;border-top:1px solid var(--hairline);padding-top:0.55rem;">
                    <b>Largest Positive Driver:</b> {f"{top_pos[0]} ({format_inr_exact(top_pos[1], 2, show_plus=True)})" if top_pos else "None"}<br>
                    <b>Largest Cost Drag:</b> {f"{top_neg[0]} ({format_inr_exact(top_neg[1], 2)})" if top_neg else "None"}<br>
                    <b>Break-Even Store Savings*:</b> {sim['breakeven_store_saving_pct']:.1f}%<br>
                    <b>Rider Cost Ceiling*:</b> ₹{max(0.0, sim['max_extra_rider_cost']):.2f}/order
                </div>
                <div style="margin-top:0.72rem;font-size:0.76rem;color:#FDE68A;background:rgba(245,158,11,0.09);border:1px solid rgba(245,158,11,0.3);border-radius:8px;padding:0.5rem 0.68rem;">
                    <b>Governance Note:</b> Do not approve full-scale rollout on modeled numbers alone. Validate actual rider payouts,
                    ETA impact, and refund rates inside a controlled pilot.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Compact Three-Scenario Statement Matrix
    ed_head("Three-Scenario Bridge Matrix", f"Side-by-side P&L reconciliation for {sim_city} (HYPOTHETICAL*)")
    m_rows = []
    for sc_name, cfg in SCENARIO_PRESETS.items():
        r = simulate_shared_night_hub(
            city_night_df, sim_city,
            float(cfg["store_cost_saving_pct"]), float(cfg["extra_rider_cost"]),
            float(cfg["delivery_fee_change"]), float(cfg["demand_change_pct"]),
            float(cfg["refund_reduction_pct"]),
        )
        m_rows.append(
            {
                "Scenario*": f"{sc_name}*",
                "Actual Baseline": r["baseline_profit"],
                "Store Savings*": r["store_cost_savings"],
                "Extra Rider*": r["additional_rider_cost"],
                "Delivery Fee*": r["delivery_fee_impact"],
                "Demand Effect*": r["demand_volume_impact"],
                "Refund Savings*": r["refund_savings"],
                "Final Outcome*": r["estimated_profit"],
            }
        )
    st.dataframe(
        pd.DataFrame(m_rows).style.format({c: "₹{:,.2f}" for c in m_rows[0] if c != "Scenario*"}),
        width="stretch", hide_index=True,
    )


# ===========================================================================
# PRESERVED TAB 4: NIGHT HOTSPOT EXPLORER
# ===========================================================================
with tab_hotspot:
    ed_head("Night Hotspot Explorer", "City × Hour Operational Matrix")
    hc1, hc2 = st.columns([1.4, 1.0])
    with hc1:
        hotspot_metric = st.selectbox(
            "Heatmap Metric",
            ["Avg Profit / Order (₹)", "Total Profit (₹)", "Order Volume", "On-Time Delivery (%)", "Refund Rate (% GMV)"],
            index=0,
        )
    with hc2:
        scope_mode = st.radio(
            "Hour Window",
            ["Night Focus (00:00–04:00 IST, excl.)", "Follow Sidebar Hour Filter"],
            horizontal=True,
        )

    hm_data = (
        city_hour_df[city_hour_df["is_night"]].copy()
        if scope_mode == "Night Focus (00:00–04:00 IST, excl.)"
        else city_hour_filtered.copy()
    )
    if selected_city != "All Cities" and scope_mode == "Night Focus (00:00–04:00 IST, excl.)":
        hm_data = hm_data[hm_data["city"] == selected_city].copy()

    if hm_data.empty:
        st.info("No order records match the current city/hour filter selection.")
    else:
        st.plotly_chart(make_hotspot_heatmap(hm_data, hotspot_metric), width="stretch", theme=None)
        st.caption(
            "Hours `04:00–06:00 IST` (excl., buckets `04` and `05`) have zero recorded orders. "
            "Night is strictly **`00:00` IST inclusive to `04:00` IST exclusive**."
        )
        bp = hm_data.loc[hm_data["avg_profit"].idxmax()]
        wp = hm_data.loc[hm_data["avg_profit"].idxmin()]
        pv = hm_data.loc[hm_data["orders"].idxmax()]
        wr = hm_data.loc[hm_data["refund_rate_pct"].idxmax()]
        o1, o2, o3, o4 = st.columns(4)
        for col, lbl, row, val_txt, cls, top_c in [
            (o1, "🏆 Strongest Margin Cell", bp, f"{format_inr_exact(bp['avg_profit'], 2)}/ord", "t-pos", "#10B981"),
            (o2, "⚠️ Deepest Loss Cell", wp, f"{format_inr_exact(wp['avg_profit'], 2)}/ord", "t-neg", "#F43F5E"),
            (o3, "📦 Peak Volume Cell", pv, f"{int(pv['orders']):,} orders", "t-cyan", "#38BDF8"),
            (o4, "↩️ Highest Refund Cell", wr, f"{wr['refund_rate_pct']:.2f}% GMV", "t-warn", "#F59E0B"),
        ]:
            with col:
                st.markdown(
                    f'<div class="mini-stat" style="border-top:3px solid {top_c};">'
                    f'<div class="mini-stat-label">{lbl}</div>'
                    f'<div class="mini-stat-main">{row["city"]} · {format_hour_window(int(row["order_hour"]), int(row["order_hour"]))}</div>'
                    f'<div class="mini-stat-val {cls}">{val_txt}</div></div>',
                    unsafe_allow_html=True,
                )

    ed_head("Night Store-Density Scorecard", "Post-Launch Fixed-Cost Absorption")
    cols_sc = ["city", "enabled_stores", "night_orders", "avg_orders_per_store_night", "variable_contribution_per_order", "fixed_store_cost", "adjusted_profit_per_order", "on_time_rate", "refund_rate_pct"]
    st.dataframe(
        city_night_filtered[cols_sc].rename(columns={
            "city": "City", "enabled_stores": "Night Stores", "night_orders": "Night Orders",
            "avg_orders_per_store_night": "Orders / Store-Night", "variable_contribution_per_order": "Var. Contrib / Ord",
            "fixed_store_cost": "Fixed Store Cost", "adjusted_profit_per_order": "Adj. Profit / Ord",
            "on_time_rate": "On-Time %", "refund_rate_pct": "Refund % (GMV)",
        }).style.format({
            "Night Orders": "{:,.0f}", "Orders / Store-Night": "{:.2f}", "Var. Contrib / Ord": "₹{:,.2f}",
            "Fixed Store Cost": "₹{:,.0f}", "Adj. Profit / Ord": "₹{:,.2f}", "On-Time %": "{:.2f}%", "Refund % (GMV)": "{:.2f}%",
        }),
        width="stretch", hide_index=True,
    )


# ===========================================================================
# PRESERVED TAB 5: EXPERIMENT & AI BUSINESS INSIGHTS
# ===========================================================================
with tab_insights:
    ed_head("Free Delivery vs. Control Experiment (M4)", f"{selected_city} · Order Lift Only — Profit Not Proven")
    ec1, ec2 = st.columns([1.05, 1.15])
    with ec1:
        st.plotly_chart(make_experiment_chart(scoped_exp_df), width="stretch", theme=None)
    with ec2:
        exp_caption = "`m4_experiment_results.csv`" if selected_city == "All Cities" else f"Filtered: {selected_city}"
        st.markdown(f"**Experiment Summary ({exp_caption})**")
        st.dataframe(scoped_exp_df.style.format({"assigned_users": "{:,.0f}", "total_night_orders": "{:,.0f}", "orders_per_user": "{:.4f}", "percentage_lift": "{:.2f}%"}), width="stretch", hide_index=True)
        st.markdown(f"**Post-Launch Unit Economics by Group ({selected_city})**")
        st.dataframe(
            scoped_exp_econ_df[["experiment_group", "orders", "avg_gmv", "avg_delivery_fee", "avg_net_revenue", "avg_var_contrib_post_refund"]].rename(columns={
                "experiment_group": "Group", "orders": "Orders", "avg_gmv": "Avg GMV",
                "avg_delivery_fee": "Avg Del. Fee", "avg_net_revenue": "Avg Net Rev", "avg_var_contrib_post_refund": "Var. Contrib / Ord*",
            }).style.format({"Orders": "{:,.0f}", "Avg GMV": "₹{:,.2f}", "Avg Del. Fee": "₹{:,.2f}", "Avg Net Rev": "₹{:,.2f}", "Var. Contrib / Ord*": "₹{:,.2f}"}),
            width="stretch", hide_index=True,
        )
        st.caption("*Excludes fixed store-cost allocation for an apples-to-apples comparison.")

    st.info(
        f"In **{selected_city}**, free delivery lifted night orders per assigned user by **+{lift:.2f}%**, **but did not prove profitability**. "
        "Delivery fees dropped from **₹25.00** to **₹0.00** while GMV stayed flat, cutting post-refund variable contribution per order."
    )

    ed_head("AI Business Insights", "OBSERVED RESULT vs. HYPOTHETICAL ESTIMATE")
    insights = generate_ai_insights(summary, city_night_df, city_hour_df, exp_df, exp_econ_df, night_day_df, selected_city, hour_start, hour_end)
    for idx in range(0, len(insights), 2):
        rcols = st.columns(2)
        for j, col in enumerate(rcols):
            if idx + j < len(insights):
                with col:
                    render_insight_card(insights[idx + j])

    with st.expander("Methodology & Verified Integrity Checks (M1–M7)"):
        mc1, mc2 = st.columns(2)
        with mc1:
            st.markdown("**Post-Launch Gross GMV (`m3_q2_net_gmv_by_city.csv`)**")
            st.dataframe(gmv_df.style.format({"net_gmv": "₹{:,.2f}"}), width="stretch", hide_index=True)
            st.caption("Saved CSV holds pre-refund gross GMV (`city_gmv`); `M6_CFO_Memo.md` reports net GMV after refunds.")
        with mc2:
            st.markdown(
                f"""
- Project-wide cleaned delivered orders: **{summary['total_cleaned_orders']:,}** (`{summary['date_min']}` → `{summary['date_max']}`).
- Active scope (**{selected_city}**): **{total_orders:,}** orders | Day: **{format_inr_exact(day_profit, 2)}** | Night: **{format_inr_exact(night_profit, 2)}** | Total: **{format_inr_exact(total_profit, 2)}**.
- Night period strictly **`00:00` IST inclusive to `04:00` IST exclusive** (hour `04` belongs to Day).
- Enabled night stores: **{summary['enabled_stores']}** × **{summary['calendar_nights']}** nights = **{summary['total_store_nights']}** store-nights (**{summary['zero_order_store_nights']}** zero-order).
- Source files in `data/`, `notebooks/`, and `reports/` were not modified.
                """
            )

st.divider()
st.caption("Zippto Night Owl · Redesigned Enterprise Analytics Command Center · Actual M1–M7 metrics strictly separated from hypothetical estimates.")
