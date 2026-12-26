"""Premium dark-navy Plotly chart builders for Zippto Night Owl Command Center."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from analytics import HealthScoreResult, format_inr, format_inr_compact, format_inr_exact

# Palette
BG_TRANSPARENT = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(148, 163, 184, 0.14)"
TEXT_PRIMARY = "#F1F5F9"
TEXT_SECONDARY = "#94A3B8"
ACCENT_CYAN = "#38BDF8"
ACCENT_INDIGO = "#818CF8"
ACCENT_EMERALD = "#10B981"
ACCENT_AMBER = "#F59E0B"
ACCENT_ROSE = "#F43F5E"
ACCENT_SLATE = "#475569"
FONT_FAMILY = "Plus Jakarta Sans, Inter, Segoe UI, sans-serif"


def _apply_theme(
    fig: go.Figure,
    title: str | None = None,
    height: int = 360,
    margin: dict[str, int] | None = None,
) -> go.Figure:
    fig.update_layout(
        title=(
            dict(
                text=title,
                font=dict(size=15, color=TEXT_PRIMARY, family=FONT_FAMILY),
                x=0.01,
                y=0.96,
                xanchor="left",
            )
            if title
            else None
        ),
        height=height,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        font=dict(family=FONT_FAMILY, color=TEXT_SECONDARY, size=12),
        margin=margin or dict(l=32, r=28, t=58 if title else 28, b=42),
        hoverlabel=dict(
            bgcolor="#0F1D33",
            bordercolor="#334E73",
            font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=12),
        ),
        xaxis=dict(
            gridcolor=GRID_COLOR,
            linecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color=TEXT_SECONDARY, size=11),
            title_font=dict(color=TEXT_SECONDARY, size=12),
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            linecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color=TEXT_SECONDARY, size=11),
            title_font=dict(color=TEXT_SECONDARY, size=12),
            zeroline=False,
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT_SECONDARY, size=11),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
        ),
    )
    return fig


def make_health_gauge(health: HealthScoreResult) -> go.Figure:
    """Create the Night Owl Health Score circular gauge (0–100)."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=health.total_score,
            number=dict(
                font=dict(size=46, color=TEXT_PRIMARY, family="JetBrains Mono, monospace"),
                suffix="",
            ),
            title=dict(
                text=(
                    f"<b>Night Owl Health Score</b><br>"
                    f"<span style='font-size:11px;color:{health.status_color};'>"
                    f"● {health.status.upper()} · {health.scope_label}</span>"
                ),
                font=dict(size=14, color=TEXT_PRIMARY, family=FONT_FAMILY),
            ),
            gauge=dict(
                axis=dict(
                    range=[0, 100],
                    tickwidth=1,
                    tickcolor="#334E73",
                    tickfont=dict(color=TEXT_SECONDARY, size=10),
                    dtick=25,
                ),
                bar=dict(color=health.status_color, thickness=0.28),
                bgcolor="rgba(15, 29, 51, 0.8)",
                borderwidth=1,
                bordercolor="rgba(148, 163, 184, 0.18)",
                steps=[
                    dict(range=[0, 40], color="rgba(244, 63, 94, 0.18)"),
                    dict(range=[40, 55], color="rgba(251, 146, 60, 0.16)"),
                    dict(range=[55, 75], color="rgba(245, 158, 11, 0.15)"),
                    dict(range=[75, 100], color="rgba(16, 185, 129, 0.16)"),
                ],
                threshold=dict(
                    line=dict(color=TEXT_PRIMARY, width=2),
                    thickness=0.72,
                    value=75,
                ),
            ),
        )
    )
    fig.update_layout(
        height=275,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        font=dict(family=FONT_FAMILY, color=TEXT_SECONDARY),
        margin=dict(l=28, r=28, t=58, b=14),
    )
    return fig


def make_day_vs_night_chart(night_day_df: pd.DataFrame) -> go.Figure:
    """Day vs Night total refund-adjusted profit comparison bar chart."""
    colors = [
        ACCENT_EMERALD if v >= 0 else ACCENT_ROSE
        for v in night_day_df["total_profit"]
    ]
    labels = [format_inr_compact(v) for v in night_day_df["total_profit"]]
    custom = [
        [int(row["total_orders"]), format_inr(row["total_profit"]), format_inr(row["avg_profit"], 2)]
        for _, row in night_day_df.iterrows()
    ]
    fig = go.Figure(
        go.Bar(
            x=night_day_df["period"],
            y=night_day_df["total_profit"],
            marker=dict(color=colors, line=dict(width=0), cornerradius=8),
            text=labels,
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=12, family="JetBrains Mono, monospace"),
            customdata=custom,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Total Profit: %{customdata[1]}<br>"
                "Orders: %{customdata[0]:,}<br>"
                "Avg Profit/Order: %{customdata[2]}<extra></extra>"
            ),
            width=0.52,
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.45)", line_width=1)
    y_max = float(night_day_df["total_profit"].max()) * 1.22
    y_min = min(float(night_day_df["total_profit"].min()) * 3.0, -3_500_000)
    _apply_theme(fig, title="Refund-Adjusted Total Profit: Day vs Night", height=360)
    fig.update_yaxes(title_text="Profit (₹)", range=[y_min, y_max], automargin=True)
    fig.update_xaxes(automargin=True)
    return fig


def make_city_profit_chart(city_df: pd.DataFrame) -> go.Figure:
    """City-wise total profit bar chart preserving city filter."""
    ordered = city_df.sort_values("total_profit", ascending=False)
    palette = [ACCENT_CYAN, ACCENT_INDIGO, "#60A5FA", "#2DD4BF"]
    bar_colors = [
        (palette[i % len(palette)] if v >= 0 else ACCENT_ROSE)
        for i, v in enumerate(ordered["total_profit"])
    ]
    fig = go.Figure(
        go.Bar(
            x=ordered["city"],
            y=ordered["total_profit"],
            marker=dict(color=bar_colors, cornerradius=8),
            text=[format_inr_compact(v) for v in ordered["total_profit"]],
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=11, family="JetBrains Mono, monospace"),
            customdata=[
                [int(r["total_orders"]), format_inr(r["total_profit"]), format_inr(r["avg_profit"], 2)]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Total Profit: %{customdata[1]}<br>"
                "Orders: %{customdata[0]:,}<br>"
                "Avg Profit/Order: %{customdata[2]}<extra></extra>"
            ),
            width=0.52,
        )
    )
    y_max = max(float(ordered["total_profit"].max()) * 1.22, 100) if not ordered.empty else 100
    _apply_theme(fig, title="Overall Profit by City (Refund-Adjusted)", height=360)
    fig.update_yaxes(title_text="Profit (₹)", range=[0, y_max], automargin=True)
    fig.update_xaxes(automargin=True)
    return fig


def make_hourly_profit_chart(hour_df: pd.DataFrame) -> go.Figure:
    """Hour-wise refund-adjusted profit trend with night zone shading (00:00–04:00 IST, excl.)."""
    if hour_df.empty:
        fig = go.Figure()
        _apply_theme(fig, title="Profit Trend by Order Hour (IST)", height=360)
        fig.add_annotation(
            text="No data in selected hour range.",
            showarrow=False,
            font=dict(color=TEXT_SECONDARY, size=13),
        )
        return fig

    ordered = hour_df.sort_values("order_hour")
    point_colors = [
        ACCENT_ROSE if v < 0 else ACCENT_CYAN for v in ordered["total_profit"]
    ]
    fig = go.Figure()

    # Shade night window if visible
    night_vis = ordered[ordered["order_hour"] <= 3]
    if not night_vis.empty:
        fig.add_vrect(
            x0=max(-0.4, float(night_vis["order_hour"].min()) - 0.4),
            x1=min(3.4, float(night_vis["order_hour"].max()) + 0.4),
            fillcolor="rgba(244, 63, 94, 0.09)",
            line_width=0,
            annotation_text="Night 00:00–04:00 (excl.)",
            annotation_position="top left",
            annotation_yshift=4,
            annotation_font=dict(color="#FDA4AF", size=10),
        )

    fig.add_trace(
        go.Scatter(
            x=ordered["order_hour"],
            y=ordered["total_profit"],
            mode="lines+markers",
            line=dict(color=ACCENT_CYAN, width=2.5),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.08)",
            marker=dict(size=8, color=point_colors, line=dict(color="#070E1A", width=1.5)),
            customdata=[
                [
                    f"{int(r['order_hour']):02d}:00–{int(r['order_hour']) + 1:02d}:00 IST (excl.)",
                    int(r["total_orders"]),
                    format_inr(r["total_profit"]),
                    format_inr(r["avg_profit"], 2),
                ]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Total Profit: %{customdata[2]}<br>"
                "Orders: %{customdata[1]:,}<br>"
                "Avg Profit/Order: %{customdata[3]}<extra></extra>"
            ),
            name="Hourly Profit",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(244, 63, 94, 0.65)", line_width=1.2)
    _apply_theme(
        fig,
        title="Profit Trend by Hour Bucket (04:00–06:00 IST, excl. has no recorded orders)",
        height=370,
        margin=dict(l=32, r=28, t=66, b=46),
    )
    fig.update_xaxes(
        title_text="Hour Bucket Start (IST) — e.g., 00 = 00:00–01:00 IST (excl.)",
        tickvals=ordered["order_hour"].tolist(),
        ticktext=[f"{int(h):02d}:00" for h in ordered["order_hour"].tolist()],
        automargin=True,
    )
    fig.update_yaxes(title_text="Profit (₹)", automargin=True)
    return fig


def make_night_contribution_chart(contrib_df: pd.DataFrame) -> go.Figure:
    """Grouped bar showing Night Variable Contribution vs Fixed Store Cost vs Net."""
    ordered = contrib_df.sort_values("total_contribution", ascending=False)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Variable Contribution",
            x=ordered["city"],
            y=ordered["variable_contribution"],
            marker=dict(color=ACCENT_EMERALD, cornerradius=6),
            hovertemplate="<b>%{x}</b><br>Variable Contrib: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Fixed Night-Store Cost",
            x=ordered["city"],
            y=ordered["fixed_store_cost"],
            marker=dict(color=ACCENT_AMBER, cornerradius=6),
            hovertemplate="<b>%{x}</b><br>Fixed Store Cost: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Net Contribution (Pre-Refund)",
            x=ordered["city"],
            y=ordered["total_contribution"],
            marker=dict(color=ACCENT_ROSE, cornerradius=6),
            hovertemplate="<b>%{x}</b><br>Net Contribution: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.45)", line_width=1)
    _apply_theme(
        fig,
        title="Night Contribution Breakdown by City (Variable vs Fixed Store Cost)",
        height=370,
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Amount (₹)")
    return fig


def make_hotspot_heatmap(
    city_hour_df: pd.DataFrame,
    metric: str,
) -> go.Figure:
    """Interactive City vs Hour heatmap for the Night Hotspot Explorer."""
    metric_config = {
        "Avg Profit / Order (₹)": {
            "col": "avg_profit",
            "colorscale": [
                [0.0, "#BE123C"],
                [0.35, "#FB7185"],
                [0.5, "#1E293B"],
                [0.7, "#38BDF8"],
                [1.0, "#10B981"],
            ],
            "zmid": 0.0,
            "fmt": lambda v: f"₹{v:.1f}",
            "cb_title": "₹ / Order",
        },
        "Total Profit (₹)": {
            "col": "total_profit",
            "colorscale": [
                [0.0, "#BE123C"],
                [0.42, "#FB7185"],
                [0.5, "#1E293B"],
                [0.75, "#38BDF8"],
                [1.0, "#10B981"],
            ],
            "zmid": 0.0,
            "fmt": lambda v: format_inr_compact(v).replace("₹", ""),
            "cb_title": "Profit (₹)",
        },
        "Order Volume": {
            "col": "orders",
            "colorscale": [
                [0.0, "#0F1D33"],
                [0.35, "#1D4ED8"],
                [0.7, "#38BDF8"],
                [1.0, "#A7F3D0"],
            ],
            "zmid": None,
            "fmt": lambda v: f"{int(v):,}",
            "cb_title": "Orders",
        },
        "On-Time Delivery (%)": {
            "col": "on_time_rate",
            "colorscale": [
                [0.0, "#9F1239"],
                [0.35, "#F59E0B"],
                [0.7, "#38BDF8"],
                [1.0, "#10B981"],
            ],
            "zmid": None,
            "fmt": lambda v: f"{v:.1f}%",
            "cb_title": "On-Time %",
        },
        "Refund Rate (% GMV)": {
            "col": "refund_rate_pct",
            "colorscale": [
                [0.0, "#10B981"],
                [0.4, "#38BDF8"],
                [0.7, "#F59E0B"],
                [1.0, "#F43F5E"],
            ],
            "zmid": None,
            "fmt": lambda v: f"{v:.2f}%",
            "cb_title": "Refund %",
        },
    }
    cfg = metric_config[metric]
    col = cfg["col"]

    cities = sorted(city_hour_df["city"].unique().tolist())
    hours = sorted(city_hour_df["order_hour"].unique().tolist())
    hour_labels = [f"{int(h):02d}:00" for h in hours]

    piv = city_hour_df.pivot(index="city", columns="order_hour", values=col).reindex(
        index=cities, columns=hours
    )
    piv_orders = city_hour_df.pivot(index="city", columns="order_hour", values="orders").reindex(
        index=cities, columns=hours
    )
    piv_avgp = city_hour_df.pivot(index="city", columns="order_hour", values="avg_profit").reindex(
        index=cities, columns=hours
    )
    piv_totp = city_hour_df.pivot(index="city", columns="order_hour", values="total_profit").reindex(
        index=cities, columns=hours
    )
    piv_ot = city_hour_df.pivot(index="city", columns="order_hour", values="on_time_rate").reindex(
        index=cities, columns=hours
    )
    piv_ref = city_hour_df.pivot(index="city", columns="order_hour", values="refund_rate_pct").reindex(
        index=cities, columns=hours
    )

    z = piv.values
    text_matrix = [
        [("" if pd.isna(v) else cfg["fmt"](v)) for v in row]
        for row in z
    ]

    # Show inline numbers cleanly when grid is compact enough
    show_text = len(hours) <= 12

    hover_text = []
    for i, city in enumerate(cities):
        row_hover = []
        for j, h in enumerate(hours):
            bucket_label = f"{int(h):02d}:00–{int(h) + 1:02d}:00 IST (excl.)"
            if pd.isna(piv_orders.iloc[i, j]):
                row_hover.append(f"<b>{city} · {bucket_label}</b><br>No orders")
            else:
                zone = "Night" if h < 4 else "Day"
                row_hover.append(
                    f"<b>{city} · {bucket_label} · {zone}</b><br>"
                    f"Orders: {int(piv_orders.iloc[i, j]):,}<br>"
                    f"Avg Profit: {format_inr(piv_avgp.iloc[i, j], 2)}<br>"
                    f"Total Profit: {format_inr(piv_totp.iloc[i, j])}<br>"
                    f"On-Time: {piv_ot.iloc[i, j]:.2f}%<br>"
                    f"Refund Rate: {piv_ref.iloc[i, j]:.2f}%"
                )
        hover_text.append(row_hover)

    heatmap_kwargs: dict[str, Any] = dict(
        z=z,
        x=hour_labels,
        y=cities,
        colorscale=cfg["colorscale"],
        text=hover_text,
        hoverinfo="text",
        xgap=3,
        ygap=3,
        colorbar=dict(
            title=dict(text=cfg["cb_title"], font=dict(color=TEXT_SECONDARY, size=11)),
            tickfont=dict(color=TEXT_SECONDARY, size=10),
            outlinewidth=0,
            thickness=14,
        ),
    )
    if cfg["zmid"] is not None:
        heatmap_kwargs["zmid"] = cfg["zmid"]

    fig = go.Figure(data=go.Heatmap(**heatmap_kwargs))
    if show_text:
        fig.update_traces(
            texttemplate="%{customdata}",
            customdata=text_matrix,
            textfont=dict(color="#FFFFFF", size=11, family="JetBrains Mono, monospace"),
        )

    height = max(290, 120 + len(cities) * 62)
    _apply_theme(
        fig,
        title=f"City × Hour Operational Heatmap — {metric}",
        height=height,
        margin=dict(l=28, r=28, t=58, b=52),
    )
    fig.update_xaxes(
        title_text="Hour Bucket Start (IST) — e.g., 00:00 = 00:00–01:00 IST (excl.)",
        side="bottom",
        automargin=True,
    )
    fig.update_yaxes(title_text="", automargin=True)
    return fig


def make_simulator_waterfall(sim: dict[str, Any]) -> go.Figure:
    """Waterfall bridge from Baseline Night Profit to Hypothetical Estimated Profit."""
    labels = [
        "Baseline<br>Profit",
        "Store Cost<br>Savings",
        "Demand<br>Volume",
        "Extra Rider<br>Cost",
        "Delivery Fee<br>Change",
        "Refund<br>Reduction",
        "Estimated<br>Profit*",
    ]
    values = [
        sim["baseline_profit"],
        sim["store_cost_savings"],
        sim["demand_volume_impact"],
        sim["additional_rider_cost"],
        sim["delivery_fee_impact"],
        sim["refund_savings"],
        sim["estimated_profit"],
    ]
    measures = ["absolute", "relative", "relative", "relative", "relative", "relative", "total"]
    text = [format_inr_compact(v) for v in values]

    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=measures,
            x=labels,
            y=values,
            text=text,
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=11, family="JetBrains Mono, monospace"),
            connector=dict(line=dict(color="rgba(148,163,184,0.35)", width=1.2, dash="dot")),
            increasing=dict(marker=dict(color=ACCENT_EMERALD, line=dict(width=0))),
            decreasing=dict(marker=dict(color=ACCENT_ROSE, line=dict(width=0))),
            totals=dict(
                marker=dict(
                    color=ACCENT_CYAN if sim["estimated_profit"] >= 0 else ACCENT_AMBER,
                    line=dict(width=0),
                )
            ),
            hovertemplate="<b>%{x}</b><br>Impact: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.5)", line_width=1)
    _apply_theme(
        fig,
        title="Hypothetical Profit Bridge — Baseline vs. Shared Hub Estimate*",
        height=405,
        margin=dict(l=32, r=28, t=62, b=60),
    )
    fig.update_yaxes(title_text="Profit (₹)", automargin=True)
    fig.update_xaxes(automargin=True)
    return fig


def make_simulator_city_comparison(city_breakdown: pd.DataFrame) -> go.Figure:
    """Side-by-side comparison of Baseline vs Estimated Hypothetical Profit by city."""
    ordered = city_breakdown.sort_values("estimated_profit", ascending=False)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Current Baseline (Actual)",
            x=ordered["city"],
            y=ordered["baseline_profit"],
            marker=dict(color=ACCENT_SLATE, cornerradius=6),
            text=[format_inr_compact(v) for v in ordered["baseline_profit"]],
            textposition="outside",
            textfont=dict(color=TEXT_SECONDARY, size=10, family="JetBrains Mono, monospace"),
            hovertemplate="<b>%{x}</b><br>Baseline Profit: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Shared Hub Estimate* (Hypothetical)",
            x=ordered["city"],
            y=ordered["estimated_profit"],
            marker=dict(
                color=[ACCENT_EMERALD if v >= 0 else ACCENT_ROSE for v in ordered["estimated_profit"]],
                cornerradius=6,
            ),
            text=[format_inr_compact(v) for v in ordered["estimated_profit"]],
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=10, family="JetBrains Mono, monospace"),
            hovertemplate="<b>%{x}</b><br>Estimated Profit*: ₹%{y:,.0f}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.5)", line_width=1)
    _apply_theme(
        fig,
        title="City Impact: Actual Baseline vs. Hypothetical Hub Estimate*",
        height=405,
        margin=dict(l=32, r=28, t=62, b=48),
    )
    fig.update_layout(barmode="group")
    fig.update_yaxes(title_text="Profit (₹)", automargin=True)
    fig.update_xaxes(automargin=True)
    return fig


def make_experiment_chart(exp_df: pd.DataFrame) -> go.Figure:
    """Orders per assigned customer: Control vs Free Delivery."""
    labels = ["Control" if g == "control" else "Free Delivery" for g in exp_df["experiment_group"]]
    colors = [ACCENT_INDIGO, ACCENT_CYAN]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=exp_df["orders_per_user"],
            marker=dict(color=colors, cornerradius=8),
            text=[f"{v:.4f}" for v in exp_df["orders_per_user"]],
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=12, family="JetBrains Mono, monospace"),
            customdata=[
                [int(r["assigned_users"]), int(r["total_night_orders"]), float(r["percentage_lift"])]
                for _, r in exp_df.iterrows()
            ],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Orders / Assigned User: %{y:.4f}<br>"
                "Assigned Users: %{customdata[0]:,}<br>"
                "Night Orders: %{customdata[1]:,}<br>"
                "Lift vs Control: %{customdata[2]:.2f}%<extra></extra>"
            ),
            width=0.45,
        )
    )
    y_max = float(exp_df["orders_per_user"].max()) * 1.26
    _apply_theme(fig, title="Night Orders per Assigned Customer (M4 Experiment)", height=360)
    fig.update_yaxes(title_text="Orders per Assigned User", range=[0, y_max], automargin=True)
    fig.update_xaxes(automargin=True)
    return fig


def make_night_vs_day_metrics_chart(
    night_avg_profit: float,
    day_avg_profit: float,
    night_avg_gmv: float,
    day_avg_gmv: float,
    night_on_time: float,
    day_on_time: float,
    night_refund: float,
    day_refund: float,
) -> go.Figure:
    """Four clean side-by-side unit-accurate subplots comparing Day vs Night KPIs."""
    fig = make_subplots(
        rows=1,
        cols=4,
        subplot_titles=(
            "Avg Profit / Order (₹)",
            "Average GMV (₹)",
            "On-Time Delivery (%)",
            "Refund Rate (% GMV)",
        ),
        horizontal_spacing=0.07,
    )
    panels = [
        (1, [day_avg_profit, night_avg_profit], [f"₹{day_avg_profit:.2f}", f"−₹{abs(night_avg_profit):.2f}" if night_avg_profit < 0 else f"₹{night_avg_profit:.2f}"], [ACCENT_EMERALD, ACCENT_ROSE]),
        (2, [day_avg_gmv, night_avg_gmv], [f"₹{day_avg_gmv:.2f}", f"₹{night_avg_gmv:.2f}"], [ACCENT_CYAN, ACCENT_INDIGO]),
        (3, [day_on_time, night_on_time], [f"{day_on_time:.2f}%", f"{night_on_time:.2f}%"], [ACCENT_SLATE, ACCENT_EMERALD]),
        (4, [day_refund, night_refund], [f"{day_refund:.2f}%", f"{night_refund:.2f}%"], [ACCENT_CYAN, ACCENT_AMBER]),
    ]
    x_labels = ["Day", "Night"]
    for col, vals, txt, colors in panels:
        fig.add_trace(
            go.Bar(
                x=x_labels,
                y=vals,
                marker=dict(color=colors, cornerradius=6),
                text=txt,
                textposition="outside",
                textfont=dict(color=TEXT_PRIMARY, size=11, family="JetBrains Mono, monospace"),
                hovertemplate=f"<b>%{{x}}</b><br>%{{y:.2f}}<extra></extra>",
                width=0.52,
                showlegend=False,
            ),
            row=1,
            col=col,
        )
        vmin, vmax = min(vals), max(vals)
        pad_top = max(abs(vmax) * 0.28, 1.0)
        pad_bot = abs(vmin) * 0.35 if vmin < 0 else 0
        fig.update_yaxes(
            range=[vmin - pad_bot if vmin < 0 else 0, vmax + pad_top],
            gridcolor=GRID_COLOR,
            linecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color=TEXT_SECONDARY, size=10),
            zeroline=vmin < 0,
            zerolinecolor="rgba(244,63,94,0.55)",
            zerolinewidth=1,
            row=1,
            col=col,
        )
        fig.update_xaxes(
            gridcolor="rgba(0,0,0,0)",
            linecolor="rgba(148,163,184,0.22)",
            tickfont=dict(color=TEXT_PRIMARY, size=11),
            row=1,
            col=col,
        )

    fig.update_layout(
        height=315,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        font=dict(family=FONT_FAMILY, color=TEXT_SECONDARY, size=11),
        margin=dict(l=24, r=24, t=56, b=34),
        hoverlabel=dict(
            bgcolor="#0F1D33",
            bordercolor="#334E73",
            font=dict(family=FONT_FAMILY, color=TEXT_PRIMARY, size=12),
        ),
    )
    for ann in fig.layout.annotations:
        ann.font = dict(size=12, color=TEXT_PRIMARY, family=FONT_FAMILY)
    return fig


def make_city_night_highlight_chart(city_night_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar ranking night refund-adjusted contribution/order, highlighting Hyderabad."""
    ordered = city_night_df.sort_values("adjusted_profit_per_order", ascending=True)
    worst_city = str(ordered.iloc[0]["city"]) if not ordered.empty else ""
    bar_colors = [
        ACCENT_ROSE if c == worst_city else "#FB923C" if v < -25 else ACCENT_CYAN
        for c, v in zip(ordered["city"], ordered["adjusted_profit_per_order"])
    ]
    labels = [
        f"{format_inr_exact(v, 2)}/ord" + ("  ⚠ Most Negative" if c == worst_city else "")
        for c, v in zip(ordered["city"], ordered["adjusted_profit_per_order"])
    ]
    fig = go.Figure(
        go.Bar(
            x=ordered["adjusted_profit_per_order"],
            y=ordered["city"],
            orientation="h",
            marker=dict(
                color=bar_colors,
                cornerradius=6,
                line=dict(
                    color=["#FDA4AF" if c == worst_city else "rgba(0,0,0,0)" for c in ordered["city"]],
                    width=1.5,
                ),
            ),
            text=labels,
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=11, family="JetBrains Mono, monospace"),
            customdata=[
                [
                    int(r["night_orders"]),
                    float(r["avg_orders_per_store_night"]),
                    format_inr_exact(r["adjusted_profit"], 2),
                    format_inr_exact(r["variable_contribution_per_order"], 2),
                ]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Refund-Adj. Profit/Order: %{x:.2f}<br>"
                "Total Night Profit: %{customdata[2]}<br>"
                "Var. Contrib/Order: %{customdata[3]}<br>"
                "Night Orders: %{customdata[0]:,}<br>"
                "Orders/Store-Night: %{customdata[1]:.1f}<extra></extra>"
            ),
            width=0.58,
        )
    )
    fig.add_vline(x=0, line_dash="dash", line_color="rgba(148,163,184,0.48)", line_width=1)
    min_x = float(ordered["adjusted_profit_per_order"].min()) if not ordered.empty else -60
    _apply_theme(
        fig,
        title="Night Refund-Adjusted Profit per Order by City (Worst Highlighted)",
        height=340,
        margin=dict(l=28, r=28, t=58, b=42),
    )
    fig.update_xaxes(title_text="₹ / Night Order (Refund-Adjusted)", range=[min_x * 1.62, 6], automargin=True)
    fig.update_yaxes(title_text="", automargin=True)
    return fig


def make_scenario_comparison_chart(comparison_df: pd.DataFrame) -> go.Figure:
    """Compare Actual Baseline against Conservative, Balanced, Optimized, and Active scenarios."""
    colors = []
    for _, row in comparison_df.iterrows():
        if row["data_type"] == "ACTUAL":
            colors.append(ACCENT_SLATE)
        elif row["estimated_profit"] >= 0:
            colors.append(ACCENT_EMERALD)
        else:
            colors.append(ACCENT_AMBER)

    text_vals = [format_inr_compact(v) for v in comparison_df["estimated_profit"]]
    fig = go.Figure(
        go.Bar(
            x=comparison_df["scenario"],
            y=comparison_df["estimated_profit"],
            marker=dict(color=colors, cornerradius=8),
            text=text_vals,
            textposition="outside",
            textfont=dict(color=TEXT_PRIMARY, size=11, family="JetBrains Mono, monospace"),
            customdata=[
                [
                    r["data_type"],
                    format_inr_exact(r["estimated_profit"], 2),
                    format_inr_exact(r["profit_delta"], 2, show_plus=True),
                    format_inr_exact(r["profit_per_order"], 2),
                ]
                for _, r in comparison_df.iterrows()
            ],
            hovertemplate=(
                "<b>%{x}</b> (%{customdata[0]})<br>"
                "Profit: %{customdata[1]}<br>"
                "vs. Baseline: %{customdata[2]}<br>"
                "Profit/Order: %{customdata[3]}<extra></extra>"
            ),
            width=0.52,
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(148,163,184,0.55)", line_width=1.2)
    y_min = min(float(comparison_df["estimated_profit"].min()), 0)
    y_max = max(float(comparison_df["estimated_profit"].max()), 0)
    span = max(y_max - y_min, 200_000)
    _apply_theme(
        fig,
        title="Scenario Comparison: Actual Baseline vs. Hypothetical Hub Models*",
        height=370,
        margin=dict(l=32, r=28, t=58, b=50),
    )
    fig.update_yaxes(
        title_text="Night Profit (₹)",
        range=[y_min - span * 0.22, y_max + span * 0.24],
        automargin=True,
    )
    fig.update_xaxes(automargin=True)
    return fig


def make_cfo_profit_bridge(sim: dict[str, Any]) -> go.Figure:
    """Centerpiece CFO financial waterfall with Actual vs. Hypothetical shaded zone divider."""
    labels = [
        "Actual Baseline<br>Night Profit",
        "Store Cost<br>Savings*",
        "Additional<br>Rider Costs*",
        "Delivery Fee /<br>Cost Impact*",
        "Demand Volume<br>Effect*",
        "Refund Reduction<br>Savings*",
        "Final Shared Hub<br>Profit*",
    ]
    values = [
        sim["baseline_profit"],
        sim["store_cost_savings"],
        sim["additional_rider_cost"],
        sim["delivery_fee_impact"],
        sim["demand_volume_impact"],
        sim["refund_savings"],
        sim["estimated_profit"],
    ]
    measures = ["absolute", "relative", "relative", "relative", "relative", "relative", "total"]
    text = [
        format_inr_exact(values[0], 0),
        format_inr_exact(values[1], 0, show_plus=True),
        format_inr_exact(values[2], 0, show_plus=True),
        format_inr_exact(values[3], 0, show_plus=True),
        format_inr_exact(values[4], 0, show_plus=True),
        format_inr_exact(values[5], 0, show_plus=True),
        format_inr_exact(values[6], 0),
    ]

    running = values[0]
    levels = [0.0, running]
    for v in values[1:-1]:
        running += v
        levels.append(running)
    levels.append(values[-1])
    y_min, y_max = min(levels), max(levels)
    span = max(y_max - y_min, 280_000)

    fig = go.Figure()
    # Shaded separation between Actual (x=0) and Hypothetical (x=1..6)
    fig.add_vrect(
        x0=-0.5, x1=0.5,
        fillcolor="rgba(16, 185, 129, 0.06)",
        line_width=0,
        layer="below",
    )
    fig.add_vrect(
        x0=0.5, x1=6.5,
        fillcolor="rgba(245, 158, 11, 0.04)",
        line_width=0,
        layer="below",
    )
    fig.add_vline(
        x=0.5,
        line_dash="dot",
        line_color="rgba(248, 250, 252, 0.32)",
        line_width=1.4,
    )
    fig.add_annotation(
        x=0, y=1.08, yref="paper",
        text="<b>VERIFIED ACTUAL</b>",
        showarrow=False,
        font=dict(size=10, color="#6EE7B7", family=FONT_FAMILY),
    )
    fig.add_annotation(
        x=3.5, y=1.08, yref="paper",
        text="<b>HYPOTHETICAL ESTIMATE* (SIMULATED PLANNING ASSUMPTIONS)</b>",
        showarrow=False,
        font=dict(size=10, color="#FDE68A", family=FONT_FAMILY),
    )

    fig.add_trace(
        go.Waterfall(
            orientation="v",
            measure=measures,
            x=labels,
            y=values,
            text=text,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_PRIMARY, size=11.5, family="JetBrains Mono, monospace"),
            connector=dict(line=dict(color="rgba(148,163,184,0.42)", width=1.4, dash="dot")),
            increasing=dict(marker=dict(color=ACCENT_EMERALD, line=dict(width=0))),
            decreasing=dict(marker=dict(color=ACCENT_ROSE, line=dict(width=0))),
            totals=dict(
                marker=dict(
                    color=ACCENT_CYAN if sim["estimated_profit"] >= 0 else ACCENT_AMBER,
                    line=dict(
                        color="#E0F2FE" if sim["estimated_profit"] >= 0 else "#FDE68A",
                        width=1.5,
                    ),
                )
            ),
            customdata=[format_inr_exact(v, 2, show_plus=(i not in (0, 6))) for i, v in enumerate(values)],
            hovertemplate="<b>%{x}</b><br>Exact Rupee Value: %{customdata}<extra></extra>",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(241,245,249,0.48)", line_width=1.3)
    _apply_theme(
        fig,
        title=None,
        height=510,
        margin=dict(l=42, r=32, t=54, b=76),
    )
    fig.update_yaxes(
        title_text="Night Profit (₹)",
        range=[y_min - span * 0.22, y_max + span * 0.24],
        tickformat=",.0f",
        automargin=True,
    )
    fig.update_xaxes(automargin=True, tickfont=dict(color=TEXT_PRIMARY, size=11))
    return fig


def make_masthead_health_ring(health: HealthScoreResult) -> go.Figure:
    """Compact, borderless radial Night Health Ring designed to sit inside the executive masthead."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=health.total_score,
            number=dict(
                font=dict(size=42, color="#F8FAFC", family="JetBrains Mono, monospace"),
                suffix="",
            ),
            gauge=dict(
                axis=dict(range=[0, 100], visible=False),
                bar=dict(color=health.status_color, thickness=0.32),
                bgcolor="rgba(15, 29, 51, 0.72)",
                borderwidth=0,
                steps=[
                    dict(range=[0, 40], color="rgba(244,63,94,0.16)"),
                    dict(range=[40, 55], color="rgba(251,146,60,0.14)"),
                    dict(range=[55, 75], color="rgba(245,158,11,0.12)"),
                    dict(range=[75, 100], color="rgba(16,185,129,0.14)"),
                ],
                threshold=dict(line=dict(color="#F8FAFC", width=2), thickness=0.75, value=75),
            ),
        )
    )
    fig.update_layout(
        height=175,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        margin=dict(l=16, r=16, t=22, b=6),
    )
    return fig


def make_day_night_dumbbell(
    day_avg_profit: float,
    night_avg_profit: float,
    day_avg_gmv: float,
    night_avg_gmv: float,
    day_on_time: float,
    night_on_time: float,
    day_refund: float,
    night_refund: float,
    day_rider_cost: float,
    night_rider_cost: float,
) -> go.Figure:
    """5-panel horizontal dumbbell/gap comparison between Day and Night across exact unit scales."""
    titles = (
        "Avg Profit / Order (₹)  [Adj.]",
        "Average GMV (₹)",
        "On-Time Delivery (%)",
        "Refund Rate (% GMV)",
        "Avg Rider Cost / Order (₹)",
    )
    rows_data = [
        (day_avg_profit, night_avg_profit, f"₹{day_avg_profit:.2f}", format_inr_exact(night_avg_profit, 2), ACCENT_EMERALD, ACCENT_ROSE),
        (day_avg_gmv, night_avg_gmv, f"₹{day_avg_gmv:.2f}", f"₹{night_avg_gmv:.2f}", ACCENT_CYAN, ACCENT_INDIGO),
        (day_on_time, night_on_time, f"{day_on_time:.2f}%", f"{night_on_time:.2f}%", "#64748B", ACCENT_EMERALD),
        (day_refund, night_refund, f"{day_refund:.2f}%", f"{night_refund:.2f}%", ACCENT_CYAN, ACCENT_AMBER),
        (day_rider_cost, night_rider_cost, f"₹{day_rider_cost:.2f}", f"₹{night_rider_cost:.2f}", ACCENT_CYAN, ACCENT_ROSE),
    ]
    fig = make_subplots(
        rows=5, cols=1,
        subplot_titles=titles,
        vertical_spacing=0.115,
    )
    for idx, (dv, nv, d_txt, n_txt, d_col, n_col) in enumerate(rows_data, start=1):
        fig.add_trace(
            go.Scatter(
                x=[dv, nv], y=[0, 0],
                mode="lines",
                line=dict(color="rgba(148,163,184,0.42)", width=4),
                hoverinfo="skip",
                showlegend=False,
            ),
            row=idx, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=[dv], y=[0],
                mode="markers+text",
                marker=dict(size=14, color=d_col, line=dict(color="#050B16", width=2)),
                text=[f"Day: {d_txt}"],
                textposition="top center" if dv >= nv else "bottom center",
                textfont=dict(color=TEXT_PRIMARY, size=10.5, family="JetBrains Mono, monospace"),
                hovertemplate=f"<b>Day</b>: {d_txt}<extra></extra>",
                showlegend=False,
            ),
            row=idx, col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=[nv], y=[0],
                mode="markers+text",
                marker=dict(size=14, color=n_col, line=dict(color="#050B16", width=2)),
                text=[f"Night: {n_txt}"],
                textposition="bottom center" if dv >= nv else "top center",
                textfont=dict(color=TEXT_PRIMARY, size=10.5, family="JetBrains Mono, monospace"),
                hovertemplate=f"<b>Night</b>: {n_txt}<extra></extra>",
                showlegend=False,
            ),
            row=idx, col=1,
        )
        vmin, vmax = min(dv, nv), max(dv, nv)
        span = max(abs(vmax - vmin), abs(vmax) * 0.25, 1.0)
        fig.update_xaxes(
            range=[vmin - span * 0.30, vmax + span * 0.30],
            gridcolor=GRID_COLOR,
            showline=False,
            tickfont=dict(color=TEXT_SECONDARY, size=9.5),
            zeroline=(idx == 1),
            zerolinecolor="rgba(244,63,94,0.5)",
            row=idx, col=1,
        )
        fig.update_yaxes(
            range=[-1.15, 1.15],
            visible=False,
            row=idx, col=1,
        )

    fig.update_layout(
        height=495,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        font=dict(family=FONT_FAMILY, color=TEXT_SECONDARY),
        margin=dict(l=22, r=22, t=42, b=18),
        hoverlabel=dict(bgcolor="#0F1D33", bordercolor="#334E73", font=dict(color=TEXT_PRIMARY, size=12)),
    )
    for ann in fig.layout.annotations:
        ann.font = dict(size=11.5, color="#CBD5E1", family=FONT_FAMILY)
        ann.x = 0.0
        ann.xanchor = "left"
    return fig


def make_city_quadrant_chart(city_night_df: pd.DataFrame, active_city: str) -> go.Figure:
    """Bubble quadrant: Orders per Store-Night vs. Refund-Adjusted Profit/Order."""
    fig = go.Figure()
    fig.add_hrect(y0=-75, y1=0, fillcolor="rgba(244,63,94,0.06)", line_width=0, layer="below")
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(16,185,129,0.58)", line_width=1.4)
    fig.add_annotation(
        x=0.98, xref="paper", y=2,
        text="Break-Even (₹0 / ord)",
        showarrow=False,
        xanchor="right",
        font=dict(size=10, color="#6EE7B7", family=FONT_FAMILY),
    )

    for _, r in city_night_df.iterrows():
        city = r["city"]
        is_hyd = city == "Hyderabad"
        is_sel = active_city == city
        color = ACCENT_ROSE if is_hyd else ("#FB923C" if r["adjusted_profit_per_order"] < -25 else ACCENT_CYAN)
        size = max(22, float(r["night_orders"]) / 210.0)
        fig.add_trace(
            go.Scatter(
                x=[r["avg_orders_per_store_night"]],
                y=[r["adjusted_profit_per_order"]],
                mode="markers+text",
                marker=dict(
                    size=size,
                    color=color,
                    opacity=0.92 if (active_city == "All Cities" or is_sel) else 0.42,
                    line=dict(
                        color="#FFFFFF" if is_sel else ("#FDA4AF" if is_hyd else "#050B16"),
                        width=3 if is_sel else 1.8,
                    ),
                ),
                text=[f"{city}" + (" (Most Negative)" if is_hyd else "")],
                textposition="top center" if not is_hyd else "bottom center",
                textfont=dict(size=11.5, color="#F8FAFC", family=FONT_FAMILY),
                customdata=[[
                    int(r["night_orders"]),
                    format_inr_exact(r["adjusted_profit"], 2),
                    format_inr_exact(r["variable_contribution_per_order"], 2),
                    f"{r['on_time_rate']:.2f}%",
                    f"{r['refund_rate_pct']:.2f}%",
                ]],
                hovertemplate=(
                    f"<b>{city}</b><br>"
                    "Orders / Store-Night: %{x:.1f}<br>"
                    "Adj. Profit / Order: ₹%{y:.2f}<br>"
                    "Total Night Profit: %{customdata[1]}<br>"
                    "Var. Contrib / Ord: %{customdata[2]}<br>"
                    "Night Orders: %{customdata[0]:,}<br>"
                    "On-Time: %{customdata[3]} | Refund: %{customdata[4]}<extra></extra>"
                ),
                showlegend=False,
            )
        )

    _apply_theme(
        fig,
        title="Density vs. Night Profitability Quadrant (Bubble Size = Night Orders)",
        height=395,
        margin=dict(l=34, r=28, t=54, b=46),
    )
    fig.update_xaxes(title_text="Average Night Orders per Store-Night (Higher = Better Fixed-Cost Dilution)", range=[16, 52], automargin=True)
    fig.update_yaxes(title_text="Refund-Adjusted Profit / Night Order (₹)", range=[-70, 12], automargin=True)
    return fig


def make_hub_bullet_gauge(baseline_profit: float, estimated_profit: float) -> go.Figure:
    """Horizontal linear gauge tracking Baseline -> Break-Even (₹0) -> Hypothetical Profit*."""
    span_lo = min(baseline_profit, estimated_profit, -300_000) * 1.28
    span_hi = max(baseline_profit, estimated_profit, 300_000) * 1.28
    bar_color = ACCENT_EMERALD if estimated_profit >= 0 else ACCENT_AMBER
    fig = go.Figure(
        go.Indicator(
            mode="gauge",
            value=estimated_profit,
            gauge=dict(
                shape="bullet",
                axis=dict(
                    range=[span_lo, span_hi],
                    tickformat=",.0f",
                    tickfont=dict(color=TEXT_SECONDARY, size=10),
                ),
                bar=dict(color=bar_color, thickness=0.52),
                bgcolor="rgba(15,29,51,0.85)",
                borderwidth=1,
                bordercolor="rgba(148,163,184,0.2)",
                steps=[
                    dict(range=[span_lo, 0], color="rgba(244,63,94,0.20)"),
                    dict(range=[0, span_hi], color="rgba(16,185,129,0.16)"),
                ],
                threshold=dict(
                    line=dict(color="#F8FAFC", width=3),
                    thickness=0.92,
                    value=0,
                ),
            ),
        )
    )
    norm_base = (baseline_profit - span_lo) / (span_hi - span_lo) if span_hi > span_lo else 0.5
    norm_base = max(0.06, min(0.94, norm_base))
    norm_zero = (0.0 - span_lo) / (span_hi - span_lo) if span_hi > span_lo else 0.5
    norm_zero = max(0.06, min(0.94, norm_zero))
    fig.add_annotation(
        x=norm_base, xref="paper", y=0.22, yref="paper",
        text=f"Actual: {format_inr_compact(baseline_profit)}",
        showarrow=True, arrowhead=2, arrowcolor="#FDA4AF", ax=0, ay=24,
        font=dict(size=9.5, color="#FDA4AF", family="JetBrains Mono, monospace"),
    )
    fig.add_annotation(
        x=norm_zero, xref="paper", y=0.92, yref="paper",
        text="Break-Even ₹0",
        showarrow=False,
        font=dict(size=9.5, color="#F8FAFC", family="Plus Jakarta Sans, sans-serif"),
    )
    fig.update_layout(
        height=128,
        paper_bgcolor=BG_TRANSPARENT,
        plot_bgcolor=BG_TRANSPARENT,
        margin=dict(l=18, r=20, t=22, b=36),
    )
    return fig


def make_breakeven_sensitivity_chart(
    sens_df: pd.DataFrame,
    current_saving_pct: float,
    current_profit: float,
    breakeven_pct: float,
) -> go.Figure:
    """Dynamic curve showing how profit shifts across 0%–75% store-cost savings."""
    fig = go.Figure()
    pos_y = sens_df["estimated_profit"].clip(lower=0)
    neg_y = sens_df["estimated_profit"].clip(upper=0)

    fig.add_trace(
        go.Scatter(
            x=sens_df["store_saving_pct"], y=pos_y,
            fill="tozeroy", fillcolor="rgba(16,185,129,0.12)",
            line=dict(width=0), hoverinfo="skip", showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sens_df["store_saving_pct"], y=neg_y,
            fill="tozeroy", fillcolor="rgba(244,63,94,0.12)",
            line=dict(width=0), hoverinfo="skip", showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sens_df["store_saving_pct"],
            y=sens_df["estimated_profit"],
            mode="lines",
            line=dict(color=ACCENT_CYAN, width=2.8),
            customdata=[format_inr_exact(v, 2) for v in sens_df["estimated_profit"]],
            hovertemplate="Store Savings: <b>%{x:.0f}%</b><br>Estimated Profit*: %{customdata}<extra></extra>",
            name="Sensitivity Curve*",
            showlegend=False,
        )
    )
    # Break-even marker if inside 0..75%
    if 0.0 <= breakeven_pct <= 75.0:
        fig.add_trace(
            go.Scatter(
                x=[breakeven_pct], y=[0.0],
                mode="markers+text",
                marker=dict(size=11, color="#FDE68A", symbol="diamond", line=dict(color="#050B16", width=1.8)),
                text=[f"Break-even: {breakeven_pct:.1f}%"],
                textposition="bottom center",
                textfont=dict(color="#FDE68A", size=10.5, family="JetBrains Mono, monospace"),
                hovertemplate=f"<b>Break-even</b>: {breakeven_pct:.1f}% store savings<extra></extra>",
                showlegend=False,
            )
        )
    # Active slider position marker
    cur_col = ACCENT_EMERALD if current_profit >= 0 else ACCENT_ROSE
    fig.add_trace(
        go.Scatter(
            x=[current_saving_pct], y=[current_profit],
            mode="markers+text",
            marker=dict(size=15, color=cur_col, line=dict(color="#FFFFFF", width=2.5)),
            text=[f"You: {format_inr_compact(current_profit)}"],
            textposition="top center",
            textfont=dict(color="#F8FAFC", size=11, family="JetBrains Mono, monospace"),
            hovertemplate=f"<b>Current Slider</b> ({current_saving_pct:.0f}%): {format_inr_exact(current_profit, 2)}<extra></extra>",
            showlegend=False,
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color="rgba(241,245,249,0.45)", line_width=1.2)
    _apply_theme(
        fig,
        title="Live Break-Even Explorer — Store Cost Savings % vs. Hypothetical Profit*",
        height=315,
        margin=dict(l=34, r=26, t=50, b=42),
    )
    fig.update_xaxes(title_text="Store Cost Savings (%)", ticksuffix="%", range=[-2, 78], automargin=True)
    fig.update_yaxes(title_text="Estimated Profit* (₹)", tickformat=",.0f", automargin=True)
    return fig


def make_scenario_race_chart(comparison_df: pd.DataFrame) -> go.Figure:
    """Horizontal lollipop ranking comparing Baseline Actual vs. Hypothetical Hub Scenarios."""
    ordered = comparison_df.sort_values("estimated_profit", ascending=True)
    fig = go.Figure()
    for _, row in ordered.iterrows():
        val = float(row["estimated_profit"])
        col = ACCENT_SLATE if row["data_type"] == "ACTUAL" else (ACCENT_EMERALD if val >= 0 else ACCENT_AMBER)
        fig.add_trace(
            go.Scatter(
                x=[0, val], y=[row["scenario"], row["scenario"]],
                mode="lines",
                line=dict(color=col, width=7),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[val], y=[row["scenario"]],
                mode="markers+text",
                marker=dict(size=15, color=col, line=dict(color="#F8FAFC", width=1.6)),
                text=[format_inr_exact(val, 0)],
                textposition="middle right" if val >= 0 else "middle left",
                textfont=dict(color=TEXT_PRIMARY, size=10.5, family="JetBrains Mono, monospace"),
                hovertemplate=(
                    f"<b>{row['scenario']}</b> ({row['data_type']})<br>"
                    f"Profit: {format_inr_exact(val, 2)}<br>"
                    f"vs. Baseline: {format_inr_exact(row['profit_delta'], 2, show_plus=True)}<extra></extra>"
                ),
                showlegend=False,
            )
        )
    fig.add_vline(x=0, line_dash="dash", line_color="rgba(241,245,249,0.5)", line_width=1.2)
    xmin = min(float(ordered["estimated_profit"].min()), 0)
    xmax = max(float(ordered["estimated_profit"].max()), 0)
    span = max(xmax - xmin, 250_000)
    _apply_theme(
        fig,
        title="Scenario Outcome Ranking (Actual vs. Hypothetical*)",
        height=340,
        margin=dict(l=28, r=32, t=54, b=42),
    )
    fig.update_xaxes(range=[xmin - span * 0.28, xmax + span * 0.28], title_text="Night Profit (₹)", tickformat=",.0f", automargin=True)
    fig.update_yaxes(title_text="", automargin=True)
    return fig


def make_city_impact_delta_chart(city_breakdown: pd.DataFrame) -> go.Figure:
    """Diverging horizontal bar chart showing hypothetical Profit Delta* by city."""
    ordered = city_breakdown.sort_values("estimated_profit", ascending=True)
    colors = [ACCENT_EMERALD if v >= 0 else ACCENT_ROSE for v in ordered["estimated_profit"]]
    labels = [
        f"Est: {format_inr_exact(ep, 0)}  (Δ {format_inr_exact(dp, 0, show_plus=True)})"
        for ep, dp in zip(ordered["estimated_profit"], ordered["profit_delta"])
    ]
    fig = go.Figure(
        go.Bar(
            x=ordered["estimated_profit"],
            y=ordered["city"],
            orientation="h",
            marker=dict(color=colors, cornerradius=6),
            text=labels,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_PRIMARY, size=10.5, family="JetBrains Mono, monospace"),
            customdata=[
                [format_inr_exact(r["baseline_profit"], 2), format_inr_exact(r["estimated_profit"], 2), format_inr_exact(r["profit_delta"], 2, show_plus=True)]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Baseline (Actual): %{customdata[0]}<br>"
                "Estimated Profit*: %{customdata[1]}<br>"
                "Improvement*: %{customdata[2]}<extra></extra>"
            ),
            width=0.52,
        )
    )
    fig.add_vline(x=0, line_dash="dash", line_color="rgba(241,245,249,0.5)", line_width=1.2)
    xmin = min(float(ordered["estimated_profit"].min()), 0)
    xmax = max(float(ordered["estimated_profit"].max()), 0)
    span = max(xmax - xmin, 120_000)
    _apply_theme(
        fig,
        title="Estimated City Profit Outcome* (Hypothetical)",
        height=340,
        margin=dict(l=28, r=38, t=54, b=42),
    )
    fig.update_xaxes(range=[xmin - span * 0.45, xmax + span * 0.55], title_text="Estimated Night Profit* (₹)", tickformat=",.0f", automargin=True)
    fig.update_yaxes(title_text="", automargin=True)
    return fig
