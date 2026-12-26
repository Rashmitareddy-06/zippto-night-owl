"""Read-only analytics, scoring, simulation, and insight engine for Zippto Night Owl.

Reads original saved CSV reports and cleaned project outputs without modifying any
source datasets or original analysis calculations.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"
NIGHT_LAUNCH_DATE = pd.Timestamp("2026-09-28").date()
ALL_HOURS = list(range(24))
NIGHT_HOURS = [0, 1, 2, 3]  # 00:00 inclusive to 04:00 exclusive (IST)


def format_inr(value: float, decimals: int = 0) -> str:
    """Format INR values with Indian grouping (e.g., ₹2,66,11,650 or −₹7,16,014)."""
    negative = value < 0
    abs_val = abs(float(value))
    if decimals > 0:
        formatted = f"{abs_val:.{decimals}f}"
        int_part, dec_part = formatted.split(".")
    else:
        int_part, dec_part = f"{abs_val:.0f}", ""

    if len(int_part) > 3:
        last_three = int_part[-3:]
        rest = int_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        int_formatted = ",".join(reversed(groups)) + "," + last_three
    else:
        int_formatted = int_part

    sign = "−" if negative else ""
    if decimals > 0:
        return f"{sign}₹{int_formatted}.{dec_part}"
    return f"{sign}₹{int_formatted}"


def format_inr_exact(value: float, decimals: int = 2, show_plus: bool = False) -> str:
    """Format INR with standard thousands separators for exact CFO reconciliation (e.g., ₹27,327,664.18)."""
    negative = value < 0
    abs_val = abs(float(value))
    sign = "−" if negative else ("+" if show_plus and abs_val > 0 else "")
    return f"{sign}₹{abs_val:,.{decimals}f}"


def format_inr_compact(value: float) -> str:
    """Format large INR values compactly using Lakhs (L) and Crores (Cr)."""
    negative = value < 0
    abs_val = abs(float(value))
    sign = "−" if negative else ""
    if abs_val >= 1e7:
        return f"{sign}₹{abs_val / 1e7:.2f} Cr"
    if abs_val >= 1e5:
        return f"{sign}₹{abs_val / 1e5:.2f} L"
    if abs_val >= 1e3:
        return f"{sign}₹{abs_val / 1e3:.1f} K"
    return f"{sign}₹{abs_val:.0f}"

print("DEBUG BASE_DIR:", BASE_DIR)
print("DEBUG BASE_DIR exists:", BASE_DIR.exists())
print("DEBUG ROOT FILES:", [p.name for p in BASE_DIR.iterdir()])


def load_reports() -> dict[str, pd.DataFrame]:
    """Load all existing CSV reports from reports/."""
    return {
        "city": pd.read_csv(BASE_DIR / "city_wise_final.csv"),
        "hour": pd.read_csv(REPORT_DIR / "hour_wise_final.csv"),
        "night_day": pd.read_csv(REPORT_DIR / "night_vs_day_final.csv"),
        "night_day_pre_refund": pd.read_csv(REPORT_DIR / "night_vs_day_profitability.csv"),
        "experiment": pd.read_csv(REPORT_DIR / "m4_experiment_results.csv"),
        "gmv": pd.read_csv(REPORT_DIR / "m3_q2_net_gmv_by_city.csv"),
        "contribution": pd.read_csv(REPORT_DIR / "m3_q7_night_contribution_by_city.csv"),
    }


def load_cost_config() -> dict[str, Any]:
    with open(DATA_DIR / "cost_sheet.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_operational_data() -> dict[str, Any]:
    """Load cleaned order-level metrics and refund links (read-only) for rich visuals."""
    order_cols = [
        "order_id",
        "customer_id",
        "store_id",
        "city",
        "order_hour",
        "order_date",
        "is_night",
        "night_enabled",
        "gmv",
        "discount",
        "delivery_fee",
        "promised_minutes",
        "delivered_minutes",
        "rider_cost_per_order",
        "net_revenue",
        "packaging_cost",
        "night_store_cost",
        "total_cost",
        "order_profit",
        "refund_revenue_impact",
        "adjusted_order_profit",
    ]
    orders = pd.read_csv(DATA_DIR / "final_unit_economics_with_refunds.csv", usecols=order_cols)
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date
    orders["on_time"] = orders["delivered_minutes"] <= orders["promised_minutes"]
    orders["variable_contribution"] = (
        orders["net_revenue"] - orders["rider_cost_per_order"] - orders["packaging_cost"]
    )
    orders["post_refund_variable_contribution"] = (
        orders["variable_contribution"] + orders["refund_revenue_impact"]
    )

    refunds = pd.read_csv(DATA_DIR / "refund_orders.csv", usecols=["order_id", "gmv"])
    refunds["original_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)

    # Link refunds to their original delivered order attributes (matching M3 logic)
    lookup = orders[
        ["order_id", "city", "order_hour", "order_date", "is_night"]
    ].drop_duplicates("order_id")
    refunds_linked = refunds.merge(
        lookup,
        left_on="original_order_id",
        right_on="order_id",
        how="inner",
        suffixes=("_refund", "_original"),
    )
    refunds_linked["refund_gmv_abs"] = refunds_linked["gmv"].abs()

    # Pre-aggregate city x hour matrix across full cleaned dataset
    ch_orders = (
        orders.groupby(["city", "order_hour"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            total_gmv=("gmv", "sum"),
            avg_gmv=("gmv", "mean"),
            avg_net_revenue=("net_revenue", "mean"),
            avg_rider_cost=("rider_cost_per_order", "mean"),
            avg_delivery_fee=("delivery_fee", "mean"),
            avg_discount=("discount", "mean"),
            avg_profit=("adjusted_order_profit", "mean"),
            total_profit=("adjusted_order_profit", "sum"),
            total_order_profit_pre_refund=("order_profit", "sum"),
            total_refund_impact=("refund_revenue_impact", "sum"),
            total_variable_contribution=("variable_contribution", "sum"),
            total_night_store_cost=("night_store_cost", "sum"),
            on_time_rate=("on_time", lambda s: float(s.mean() * 100.0)),
            avg_delivered_minutes=("delivered_minutes", "mean"),
            avg_promised_minutes=("promised_minutes", "mean"),
        )
    )
    ch_refunds = (
        refunds_linked.groupby(["city", "order_hour"], as_index=False)
        .agg(
            refund_gmv=("refund_gmv_abs", "sum"),
            refunded_orders=("original_order_id", "nunique"),
        )
    )
    city_hour = ch_orders.merge(ch_refunds, on=["city", "order_hour"], how="left")
    city_hour["refund_gmv"] = city_hour["refund_gmv"].fillna(0.0)
    city_hour["refunded_orders"] = city_hour["refunded_orders"].fillna(0).astype(int)
    city_hour["refund_rate_pct"] = np.where(
        city_hour["total_gmv"] > 0,
        city_hour["refund_gmv"] / city_hour["total_gmv"] * 100.0,
        0.0,
    )
    city_hour["is_night"] = city_hour["order_hour"].isin(NIGHT_HOURS)

    # Post-launch summary (matching M3 Q3, Q4, Q5, Q6, Q7, Q8, Q9)
    post = orders[orders["order_date"] >= NIGHT_LAUNCH_DATE]
    post_night = post[post["is_night"]]
    post_day = post[~post["is_night"]]
    post_ref = refunds_linked[refunds_linked["order_date"] >= NIGHT_LAUNCH_DATE]
    post_ref_night = post_ref[post_ref["is_night"]]
    post_ref_day = post_ref[~post_ref["is_night"]]

    stores = pd.read_csv(DATA_DIR / "stores.csv")
    enabled_stores = stores[stores["night_enabled"].astype(str).str.lower().isin(["true", "1"])]
    last_date = post["order_date"].max()
    num_nights = len(pd.date_range(start=NIGHT_LAUNCH_DATE, end=last_date, freq="D"))

    # Night store-night density by city
    active_sn = (
        post_night.groupby(["city", "store_id", "order_date"])["order_id"]
        .count()
        .reset_index(name="night_orders")
    )
    store_density = (
        active_sn.groupby("city", as_index=False)
        .agg(
            active_store_nights=("night_orders", "count"),
            avg_orders_per_store_night=("night_orders", "mean"),
            min_orders_per_store_night=("night_orders", "min"),
            max_orders_per_store_night=("night_orders", "max"),
        )
    )
    enabled_counts = (
        enabled_stores.groupby("city", as_index=False)["store_id"]
        .nunique()
        .rename(columns={"store_id": "enabled_stores"})
    )
    store_density = store_density.merge(enabled_counts, on="city", how="left")
    store_density["total_store_nights"] = store_density["enabled_stores"] * num_nights
    store_density["zero_order_store_nights"] = (
        store_density["total_store_nights"] - store_density["active_store_nights"]
    )

    # Post-launch city-level night scorecard (includes refund rate, on-time, unit economics)
    city_night_rows = []
    for city_name, grp in post_night.groupby("city"):
        ref_grp = post_ref_night[post_ref_night["city"] == city_name]
        gmv_sum = float(grp["gmv"].sum())
        ref_gmv = float(ref_grp["refund_gmv_abs"].sum())
        city_night_rows.append(
            {
                "city": city_name,
                "night_orders": int(len(grp)),
                "night_gmv": gmv_sum,
                "avg_gmv": float(grp["gmv"].mean()),
                "avg_discount": float(grp["discount"].mean()),
                "avg_delivery_fee": float(grp["delivery_fee"].mean()),
                "avg_net_revenue": float(grp["net_revenue"].mean()),
                "avg_rider_cost": float(grp["rider_cost_per_order"].mean()),
                "avg_packaging_cost": float(grp["packaging_cost"].mean()),
                "variable_contribution": float(grp["variable_contribution"].sum()),
                "variable_contribution_per_order": float(grp["variable_contribution"].mean()),
                "fixed_store_cost": float(grp["night_store_cost"].sum()),
                "pre_refund_profit": float(grp["order_profit"].sum()),
                "pre_refund_profit_per_order": float(grp["order_profit"].mean()),
                "refund_revenue_impact": float(grp["refund_revenue_impact"].sum()),
                "refund_gmv": ref_gmv,
                "refund_rate_pct": (ref_gmv / gmv_sum * 100.0) if gmv_sum > 0 else 0.0,
                "refunded_orders": int(ref_grp["original_order_id"].nunique()),
                "on_time_rate": float(grp["on_time"].mean() * 100.0),
                "adjusted_profit": float(grp["adjusted_order_profit"].sum()),
                "adjusted_profit_per_order": float(grp["adjusted_order_profit"].mean()),
                "avg_delivered_minutes": float(grp["delivered_minutes"].mean()),
                "avg_promised_minutes": float(grp["promised_minutes"].mean()),
            }
        )
    city_night = pd.DataFrame(city_night_rows).sort_values("city").reset_index(drop=True)
    city_night = city_night.merge(store_density, on="city", how="left")

    # Night repeat rate (post-launch)
    night_cust_counts = post_night.groupby("customer_id")["order_id"].count()
    repeat_customers = int((night_cust_counts >= 2).sum())
    unique_night_customers = int(len(night_cust_counts))
    night_repeat_rate = (
        repeat_customers / unique_night_customers * 100.0 if unique_night_customers > 0 else 0.0
    )

    # Experiment unit economics breakdown (joining experiment_assignment.csv with post-launch night orders)
    assignment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")
    post_night_exp = post_night.merge(
        assignment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="left",
    )
    exp_econ = (
        post_night_exp.groupby("experiment_group", as_index=False)
        .agg(
            orders=("order_id", "count"),
            avg_gmv=("gmv", "mean"),
            avg_discount=("discount", "mean"),
            avg_delivery_fee=("delivery_fee", "mean"),
            avg_net_revenue=("net_revenue", "mean"),
            avg_rider_cost=("rider_cost_per_order", "mean"),
            avg_var_contrib_pre_refund=("variable_contribution", "mean"),
            avg_var_contrib_post_refund=("post_refund_variable_contribution", "mean"),
            total_var_contrib_post_refund=("post_refund_variable_contribution", "sum"),
            avg_adjusted_profit=("adjusted_order_profit", "mean"),
            total_adjusted_profit=("adjusted_order_profit", "sum"),
        )
    )

    # Day & Night baselines (post-launch, matching M3 & M6 CFO Memo)
    day_gmv_sum = float(post_day["gmv"].sum())
    night_gmv_sum = float(post_night["gmv"].sum())
    day_ref_gmv = float(post_ref_day["refund_gmv_abs"].sum())
    night_ref_gmv = float(post_ref_night["refund_gmv_abs"].sum())

    # Full 16-week Day vs. Night table grouped by city (matches night_vs_day_final.csv & city_wise_final.csv)
    orders["period_label"] = np.where(
        orders["is_night"], "Night (12 AM - 4 AM)", "Day (4 AM - 12 AM)"
    )
    city_night_day = (
        orders.groupby(["city", "period_label"], as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            total_profit=("adjusted_order_profit", "sum"),
            avg_profit=("adjusted_order_profit", "mean"),
        )
    )

    # Post-launch city-level Day metrics (for Day vs. Night Face-Off when filtered by city)
    city_day_rows = []
    for city_name, grp in post_day.groupby("city"):
        ref_grp = post_ref_day[post_ref_day["city"] == city_name]
        gmv_sum = float(grp["gmv"].sum())
        ref_gmv = float(ref_grp["refund_gmv_abs"].sum())
        city_day_rows.append(
            {
                "city": city_name,
                "day_orders_post_launch": int(len(grp)),
                "avg_gmv": float(grp["gmv"].mean()),
                "avg_rider_cost": float(grp["rider_cost_per_order"].mean()),
                "on_time_rate": float(grp["on_time"].mean() * 100.0),
                "refund_gmv": ref_gmv,
                "refund_rate_pct": (ref_gmv / gmv_sum * 100.0) if gmv_sum > 0 else 0.0,
                "pre_refund_profit_per_order": float(grp["order_profit"].mean()),
                "adjusted_profit": float(grp["adjusted_order_profit"].sum()),
                "adjusted_profit_per_order": float(grp["adjusted_order_profit"].mean()),
            }
        )
    city_day = pd.DataFrame(city_day_rows).sort_values("city").reset_index(drop=True)

    # City-level night repeat rate (post-launch)
    city_repeat = {}
    for city_name, grp in post_night.groupby("city"):
        cc = grp.groupby("customer_id")["order_id"].count()
        city_repeat[city_name] = float((cc >= 2).mean() * 100.0) if len(cc) > 0 else 0.0
    city_night["repeat_rate_pct"] = city_night["city"].map(city_repeat).fillna(0.0)

    # City-level experiment summary & unit economics (uses customers.csv for assigned user city)
    customers = pd.read_csv(DATA_DIR / "customers.csv", usecols=["customer_id", "city"])
    assignment_city = assignment.merge(customers, on="customer_id", how="left")
    cust_night_counts = (
        post_night.groupby(["customer_id"], as_index=False)["order_id"]
        .count()
        .rename(columns={"order_id": "night_orders"})
    )
    assign_with_orders = assignment_city.merge(cust_night_counts, on="customer_id", how="left")
    assign_with_orders["night_orders"] = assign_with_orders["night_orders"].fillna(0)
    city_exp = (
        assign_with_orders.groupby(["city", "experiment_group"], as_index=False)
        .agg(
            assigned_users=("customer_id", "nunique"),
            total_night_orders=("night_orders", "sum"),
        )
    )
    city_exp["orders_per_user"] = city_exp["total_night_orders"] / city_exp["assigned_users"]
    ctrl_map = (
        city_exp[city_exp["experiment_group"] == "control"]
        .set_index("city")["orders_per_user"]
        .to_dict()
    )
    city_exp["percentage_lift"] = city_exp.apply(
        lambda r: (
            0.0
            if r["experiment_group"] == "control"
            else round(((r["orders_per_user"] - ctrl_map[r["city"]]) / ctrl_map[r["city"]]) * 100.0, 2)
        ),
        axis=1,
    )
    city_exp_econ = (
        post_night_exp.groupby(["city", "experiment_group"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            avg_gmv=("gmv", "mean"),
            avg_discount=("discount", "mean"),
            avg_delivery_fee=("delivery_fee", "mean"),
            avg_net_revenue=("net_revenue", "mean"),
            avg_rider_cost=("rider_cost_per_order", "mean"),
            avg_var_contrib_pre_refund=("variable_contribution", "mean"),
            avg_var_contrib_post_refund=("post_refund_variable_contribution", "mean"),
            total_var_contrib_post_refund=("post_refund_variable_contribution", "sum"),
            avg_adjusted_profit=("adjusted_order_profit", "mean"),
            total_adjusted_profit=("adjusted_order_profit", "sum"),
        )
    )

    summary = {
        "total_cleaned_orders": int(len(orders)),
        "post_launch_orders": int(len(post)),
        "date_min": str(orders["order_date"].min()),
        "date_max": str(orders["order_date"].max()),
        "launch_date": str(NIGHT_LAUNCH_DATE),
        "calendar_nights": int(num_nights),
        "enabled_stores": int(len(enabled_stores)),
        "total_store_nights": int(len(enabled_stores) * num_nights),
        "zero_order_store_nights": int(store_density["zero_order_store_nights"].sum()),
        "night_order_share_pct": float(len(post_night) / len(post) * 100.0),
        "night_orders": int(len(post_night)),
        "day_orders_post_launch": int(len(post_day)),
        "night_avg_gmv": float(post_night["gmv"].mean()),
        "day_avg_gmv": float(post_day["gmv"].mean()),
        "night_avg_net_revenue": float(post_night["net_revenue"].mean()),
        "day_avg_net_revenue": float(post_day["net_revenue"].mean()),
        "night_avg_rider_cost": float(post_night["rider_cost_per_order"].mean()),
        "day_avg_rider_cost_post_launch": float(post_day["rider_cost_per_order"].mean()),
        "night_on_time_pct": float(post_night["on_time"].mean() * 100.0),
        "day_on_time_pct": float(post_day["on_time"].mean() * 100.0),
        "night_refund_rate_pct": (night_ref_gmv / night_gmv_sum * 100.0) if night_gmv_sum > 0 else 0.0,
        "day_refund_rate_pct": (day_ref_gmv / day_gmv_sum * 100.0) if day_gmv_sum > 0 else 0.0,
        "night_contrib_per_order_pre_refund": float(post_night["order_profit"].mean()),
        "night_contrib_per_order_post_refund": float(post_night["adjusted_order_profit"].mean()),
        "day_contrib_per_order_post_launch": float(post_day["order_profit"].mean()),
        "night_variable_contrib_total": float(post_night["variable_contribution"].sum()),
        "night_variable_contrib_per_order": float(post_night["variable_contribution"].mean()),
        "night_fixed_store_cost_total": float(post_night["night_store_cost"].sum()),
        "night_refund_revenue_impact": float(post_night["refund_revenue_impact"].sum()),
        "all_refund_revenue_impact": float(orders["refund_revenue_impact"].sum()),
        "night_repeat_rate_pct": float(night_repeat_rate),
        "unique_night_customers": unique_night_customers,
        "repeat_night_customers": repeat_customers,
        "missing_hours": [h for h in ALL_HOURS if h not in set(orders["order_hour"].unique())],
    }

    return {
        "city_hour": city_hour,
        "city_night": city_night,
        "city_day": city_day,
        "city_night_day": city_night_day,
        "city_exp": city_exp,
        "city_exp_econ": city_exp_econ,
        "store_density": store_density,
        "exp_econ": exp_econ,
        "summary": summary,
        "costs": load_cost_config(),
    }


def get_scoped_metrics(
    ops: dict[str, Any],
    reports: dict[str, pd.DataFrame],
    selected_city: str,
) -> dict[str, Any]:
    """Return strictly city-scoped metrics (All Cities matches saved CSV reports exactly)."""
    summary = ops["summary"]
    if selected_city == "All Cities":
        nd_df = reports["night_day"].copy()
        exp_df = reports["experiment"].copy()
        exp_econ_df = ops["exp_econ"].copy()
        day_r = nd_df.loc[nd_df["period"].str.startswith("Day")].iloc[0]
        night_r = nd_df.loc[nd_df["period"].str.startswith("Night")].iloc[0]
        ctrl_rate = float(exp_df.loc[exp_df["experiment_group"] == "control", "orders_per_user"].iloc[0])
        free_rate = float(exp_df.loc[exp_df["experiment_group"] == "free_delivery", "orders_per_user"].iloc[0])
        return {
            "scope": "All Cities",
            "total_orders": int(nd_df["total_orders"].sum()),
            "day_orders": int(day_r["total_orders"]),
            "night_orders": int(night_r["total_orders"]),
            "night_order_share_pct": float(summary["night_order_share_pct"]),
            "day_profit": float(day_r["total_profit"]),
            "night_profit": float(night_r["total_profit"]),
            "total_profit": float(day_r["total_profit"] + night_r["total_profit"]),
            "day_avg_profit_adj": float(day_r["avg_profit"]),
            "night_avg_profit_adj": float(night_r["avg_profit"]),
            "avg_profit_per_order": float((day_r["total_profit"] + night_r["total_profit"]) / nd_df["total_orders"].sum()),
            "night_margin_m3": float(summary["night_contrib_per_order_pre_refund"]),
            "night_variable_contrib_per_order": float(summary["night_variable_contrib_per_order"]),
            "night_fixed_store_cost_total": float(summary["night_fixed_store_cost_total"]),
            "night_avg_net_revenue": float(summary["night_avg_net_revenue"]),
            "day_avg_gmv": float(summary["day_avg_gmv"]),
            "night_avg_gmv": float(summary["night_avg_gmv"]),
            "day_on_time_pct": float(summary["day_on_time_pct"]),
            "night_on_time_pct": float(summary["night_on_time_pct"]),
            "day_refund_rate_pct": float(summary["day_refund_rate_pct"]),
            "night_refund_rate_pct": float(summary["night_refund_rate_pct"]),
            "day_avg_rider_cost": float(summary["day_avg_rider_cost_post_launch"]),
            "night_avg_rider_cost": float(summary["night_avg_rider_cost"]),
            "day_contrib_per_order_post_launch": float(summary["day_contrib_per_order_post_launch"]),
            "night_repeat_rate_pct": float(summary["night_repeat_rate_pct"]),
            "control_rate": ctrl_rate,
            "free_rate": free_rate,
            "lift_pct": ((free_rate - ctrl_rate) / ctrl_rate) * 100.0,
            "night_day_df": nd_df,
            "exp_df": exp_df,
            "exp_econ_df": exp_econ_df,
        }

    # Single-city scope computed strictly from city-filtered rows
    c_nd = ops["city_night_day"][ops["city_night_day"]["city"] == selected_city].copy()
    c_nd = c_nd.rename(columns={"period_label": "period"})
    day_r = c_nd.loc[c_nd["period"].str.startswith("Day")].iloc[0]
    night_r = c_nd.loc[c_nd["period"].str.startswith("Night")].iloc[0]

    cn = ops["city_night"][ops["city_night"]["city"] == selected_city].iloc[0]
    cd = ops["city_day"][ops["city_day"]["city"] == selected_city].iloc[0]
    c_exp = ops["city_exp"][ops["city_exp"]["city"] == selected_city].drop(columns=["city"]).copy()
    c_exp_econ = ops["city_exp_econ"][ops["city_exp_econ"]["city"] == selected_city].drop(columns=["city"]).copy()

    tot_ord = int(day_r["total_orders"] + night_r["total_orders"])
    d_prof = float(day_r["total_profit"])
    n_prof = float(night_r["total_profit"])
    post_tot = int(cn["night_orders"]) + int(cd["day_orders_post_launch"])
    ctrl_rate = float(c_exp.loc[c_exp["experiment_group"] == "control", "orders_per_user"].iloc[0])
    free_rate = float(c_exp.loc[c_exp["experiment_group"] == "free_delivery", "orders_per_user"].iloc[0])

    return {
        "scope": selected_city,
        "total_orders": tot_ord,
        "day_orders": int(day_r["total_orders"]),
        "night_orders": int(night_r["total_orders"]),
        "night_order_share_pct": (int(cn["night_orders"]) / post_tot * 100.0) if post_tot > 0 else 0.0,
        "day_profit": d_prof,
        "night_profit": n_prof,
        "total_profit": d_prof + n_prof,
        "day_avg_profit_adj": float(day_r["avg_profit"]),
        "night_avg_profit_adj": float(night_r["avg_profit"]),
        "avg_profit_per_order": ((d_prof + n_prof) / tot_ord) if tot_ord > 0 else 0.0,
        "night_margin_m3": float(cn["pre_refund_profit_per_order"]),
        "night_variable_contrib_per_order": float(cn["variable_contribution_per_order"]),
        "night_fixed_store_cost_total": float(cn["fixed_store_cost"]),
        "night_avg_net_revenue": float(cn["avg_net_revenue"]),
        "day_avg_gmv": float(cd["avg_gmv"]),
        "night_avg_gmv": float(cn["avg_gmv"]),
        "day_on_time_pct": float(cd["on_time_rate"]),
        "night_on_time_pct": float(cn["on_time_rate"]),
        "day_refund_rate_pct": float(cd["refund_rate_pct"]),
        "night_refund_rate_pct": float(cn["refund_rate_pct"]),
        "day_avg_rider_cost": float(cd["avg_rider_cost"]),
        "night_avg_rider_cost": float(cn["avg_rider_cost"]),
        "day_contrib_per_order_post_launch": float(cd["pre_refund_profit_per_order"]),
        "night_repeat_rate_pct": float(cn["repeat_rate_pct"]),
        "control_rate": ctrl_rate,
        "free_rate": free_rate,
        "lift_pct": ((free_rate - ctrl_rate) / ctrl_rate) * 100.0,
        "night_day_df": c_nd[["period", "total_orders", "total_profit", "avg_profit"]].sort_values("period").reset_index(drop=True),
        "exp_df": c_exp.sort_values("experiment_group").reset_index(drop=True),
        "exp_econ_df": c_exp_econ.sort_values("experiment_group").reset_index(drop=True),
    }


def format_hour_window(hour_start: int, hour_end: int) -> str:
    """Format an inclusive hour-bucket selection as a half-open IST interval [start, end+1)."""
    if hour_start > hour_end:
        return "Invalid Range"
    end_excl = hour_end + 1
    end_label = "24:00" if end_excl == 24 else f"{end_excl:02d}:00"
    return f"{hour_start:02d}:00–{end_label} IST (excl.)"


@dataclass
class HealthScoreResult:
    total_score: float
    status: str
    status_color: str
    scope_label: str
    margin_per_order: float
    margin_pct_of_net_rev: float
    margin_score: float
    margin_weighted_pts: float
    refund_rate_pct: float
    refund_score: float
    refund_weighted_pts: float
    on_time_pct: float
    on_time_score: float
    on_time_weighted_pts: float
    points_to_watchlist: float
    points_to_healthy: float
    weights: dict[str, float]


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def compute_night_health_score(
    margin_per_order: float,
    avg_net_revenue: float,
    refund_rate_pct: float,
    on_time_pct: float,
    scope_label: str = "All Cities",
) -> HealthScoreResult:
    """Compute the composite Night Owl Health Score (0-100).

    Analytical diagnostic weights (clearly surfaced in the UI):
    - Contribution Margin per Night Order: 50%
      Linear scale: <= -₹60 -> 0 pts, ₹0 -> 50 pts, >= +₹60 -> 100 pts.
    - Refund Rate (% of GMV): 25%
      Linear scale: >= 5.0% -> 0 pts, 2.5% -> 50 pts, <= 0.5% -> 100 pts.
    - On-Time Delivery (%): 25%
      Linear scale: <= 50% -> 0 pts, 75% -> 50 pts, >= 95% -> 100 pts.
    """
    weights = {"margin": 0.50, "refund": 0.25, "on_time": 0.25}

    margin_score = _clamp(((margin_per_order + 60.0) / 120.0) * 100.0)
    refund_score = _clamp(((5.0 - refund_rate_pct) / (5.0 - 0.5)) * 100.0)
    on_time_score = _clamp(((on_time_pct - 50.0) / (95.0 - 50.0)) * 100.0)

    margin_weighted_pts = margin_score * weights["margin"]
    refund_weighted_pts = refund_score * weights["refund"]
    on_time_weighted_pts = on_time_score * weights["on_time"]

    total_score = margin_weighted_pts + refund_weighted_pts + on_time_weighted_pts

    if total_score >= 75:
        status, color = "Healthy", "#10B981"
    elif total_score >= 55:
        status, color = "Watchlist", "#F59E0B"
    elif total_score >= 40:
        status, color = "At Risk", "#FB923C"
    else:
        status, color = "Critical", "#F43F5E"

    margin_pct = (margin_per_order / avg_net_revenue * 100.0) if avg_net_revenue > 0 else 0.0

    return HealthScoreResult(
        total_score=round(total_score, 1),
        status=status,
        status_color=color,
        scope_label=scope_label,
        margin_per_order=margin_per_order,
        margin_pct_of_net_rev=margin_pct,
        margin_score=round(margin_score, 1),
        margin_weighted_pts=round(margin_weighted_pts, 1),
        refund_rate_pct=refund_rate_pct,
        refund_score=round(refund_score, 1),
        refund_weighted_pts=round(refund_weighted_pts, 1),
        on_time_pct=on_time_pct,
        on_time_score=round(on_time_score, 1),
        on_time_weighted_pts=round(on_time_weighted_pts, 1),
        points_to_watchlist=round(max(0.0, 55.0 - total_score), 1),
        points_to_healthy=round(max(0.0, 75.0 - total_score), 1),
        weights=weights,
    )


def simulate_shared_night_hub(
    city_night_df: pd.DataFrame,
    selected_city: str,
    store_cost_saving_pct: float,
    extra_rider_cost_per_order: float,
    delivery_fee_change: float,
    demand_change_pct: float,
    refund_reduction_pct: float,
) -> dict[str, Any]:
    """Hypothetical Shared Night Hub profit simulator.

    All outputs are hypothetical planning estimates grounded in the actual
    post-launch night unit economics (refund-adjusted baseline).
    """
    scoped = (
        city_night_df.copy()
        if selected_city == "All Cities"
        else city_night_df[city_night_df["city"] == selected_city].copy()
    )

    demand_factor = 1.0 + (demand_change_pct / 100.0)
    store_saving_factor = store_cost_saving_pct / 100.0
    refund_red_factor = refund_reduction_pct / 100.0

    # Baseline components (exact historical post-launch figures)
    base_orders = float(scoped["night_orders"].sum())
    base_var_contrib = float(scoped["variable_contribution"].sum())
    base_fixed_cost = float(scoped["fixed_store_cost"].sum())
    base_refund_impact = float(scoped["refund_revenue_impact"].sum())  # negative number
    base_profit = float(scoped["adjusted_profit"].sum())

    # Step-by-step waterfall components (hypothetical)
    sim_orders = base_orders * demand_factor
    store_cost_savings = base_fixed_cost * store_saving_factor
    demand_volume_impact = (
        (base_var_contrib + base_refund_impact) * (demand_factor - 1.0)
    )
    additional_rider_cost = -(sim_orders * extra_rider_cost_per_order)
    delivery_fee_impact = sim_orders * delivery_fee_change
    # Refund revenue impact scales with demand first, then reduced by refund_reduction_pct
    refund_savings = (-base_refund_impact * demand_factor) * refund_red_factor

    sim_profit = (
        base_profit
        + store_cost_savings
        + demand_volume_impact
        + additional_rider_cost
        + delivery_fee_impact
        + refund_savings
    )
    delta_profit = sim_profit - base_profit
    sim_profit_per_order = (sim_profit / sim_orders) if sim_orders > 0 else 0.0
    base_profit_per_order = (base_profit / base_orders) if base_orders > 0 else 0.0

    # Exact algebraic break-even checks holding other levers at current slider values
    profit_without_store_saving = sim_profit - store_cost_savings
    breakeven_store_saving_pct = (
        (-profit_without_store_saving / base_fixed_cost) * 100.0
        if base_fixed_cost > 0
        else 0.0
    )
    profit_before_extra_rider = sim_profit - additional_rider_cost
    max_extra_rider_cost = (
        profit_before_extra_rider / sim_orders if sim_orders > 0 else 0.0
    )

    # City-level simulated breakdown
    city_rows = []
    for _, row in scoped.iterrows():
        c_base_orders = float(row["night_orders"])
        c_sim_orders = c_base_orders * demand_factor
        c_base_var = float(row["variable_contribution"])
        c_base_fixed = float(row["fixed_store_cost"])
        c_base_ref = float(row["refund_revenue_impact"])
        c_base_profit = float(row["adjusted_profit"])

        c_store_save = c_base_fixed * store_saving_factor
        c_demand_eff = (c_base_var + c_base_ref) * (demand_factor - 1.0)
        c_rider_add = -(c_sim_orders * extra_rider_cost_per_order)
        c_fee_eff = c_sim_orders * delivery_fee_change
        c_ref_save = (-c_base_ref * demand_factor) * refund_red_factor
        c_sim_profit = (
            c_base_profit
            + c_store_save
            + c_demand_eff
            + c_rider_add
            + c_fee_eff
            + c_ref_save
        )
        city_rows.append(
            {
                "city": row["city"],
                "baseline_orders": int(round(c_base_orders)),
                "estimated_orders": int(round(c_sim_orders)),
                "baseline_profit": c_base_profit,
                "estimated_profit": c_sim_profit,
                "profit_delta": c_sim_profit - c_base_profit,
                "estimated_profit_per_order": (
                    c_sim_profit / c_sim_orders if c_sim_orders > 0 else 0.0
                ),
            }
        )

    return {
        "scope_city": selected_city,
        "baseline_orders": base_orders,
        "estimated_orders": sim_orders,
        "baseline_fixed_cost": base_fixed_cost,
        "estimated_fixed_cost": base_fixed_cost - store_cost_savings,
        "baseline_profit": base_profit,
        "estimated_profit": sim_profit,
        "profit_delta": delta_profit,
        "baseline_profit_per_order": base_profit_per_order,
        "estimated_profit_per_order": sim_profit_per_order,
        "store_cost_savings": store_cost_savings,
        "demand_volume_impact": demand_volume_impact,
        "additional_rider_cost": additional_rider_cost,
        "delivery_fee_impact": delivery_fee_impact,
        "refund_savings": refund_savings,
        "breakeven_store_saving_pct": breakeven_store_saving_pct,
        "max_extra_rider_cost": max_extra_rider_cost,
        "city_breakdown": pd.DataFrame(city_rows),
        "is_profitable": sim_profit >= 0,
    }


SCENARIO_PRESETS: dict[str, dict[str, Any]] = {
    "Conservative Hub": {
        "tag": "LOW CONSOLIDATION",
        "accent": "#F59E0B",
        "summary": "Modest hub consolidation protecting SLA and minimizing operational disruption.",
        "store_cost_saving_pct": 25,
        "extra_rider_cost": 6,
        "delivery_fee_change": 0,
        "demand_change_pct": -5,
        "refund_reduction_pct": 5,
    },
    "Balanced Hub": {
        "tag": "RECOMMENDED TEST",
        "accent": "#38BDF8",
        "summary": "2-hub consolidation pilot per city with modest fee offset and quality focus.",
        "store_cost_saving_pct": 50,
        "extra_rider_cost": 8,
        "delivery_fee_change": 5,
        "demand_change_pct": 0,
        "refund_reduction_pct": 10,
    },
    "Optimized Hub": {
        "tag": "STRETCH TARGET",
        "accent": "#10B981",
        "summary": "High-efficiency hub model combining fee discipline, batching, and refund control.",
        "store_cost_saving_pct": 50,
        "extra_rider_cost": 5,
        "delivery_fee_change": 10,
        "demand_change_pct": 3,
        "refund_reduction_pct": 20,
    },
}


def build_scenario_comparison(
    city_night_df: pd.DataFrame,
    selected_city: str,
    active_sim: dict[str, Any],
    active_label: str = "Active Selection*",
) -> pd.DataFrame:
    """Build a side-by-side comparison table across Baseline, 3 named scenarios, and Active selection."""
    rows = [
        {
            "scenario": "Current Baseline (Actual)",
            "data_type": "ACTUAL",
            "orders": active_sim["baseline_orders"],
            "fixed_store_cost": active_sim["baseline_fixed_cost"],
            "estimated_profit": active_sim["baseline_profit"],
            "profit_delta": 0.0,
            "profit_per_order": active_sim["baseline_profit_per_order"],
            "store_cost_saving_pct": 0,
            "extra_rider_cost": 0,
            "delivery_fee_change": 0,
            "demand_change_pct": 0,
            "refund_reduction_pct": 0,
        }
    ]
    for name, cfg in SCENARIO_PRESETS.items():
        res = simulate_shared_night_hub(
            city_night_df=city_night_df,
            selected_city=selected_city,
            store_cost_saving_pct=float(cfg["store_cost_saving_pct"]),
            extra_rider_cost_per_order=float(cfg["extra_rider_cost"]),
            delivery_fee_change=float(cfg["delivery_fee_change"]),
            demand_change_pct=float(cfg["demand_change_pct"]),
            refund_reduction_pct=float(cfg["refund_reduction_pct"]),
        )
        rows.append(
            {
                "scenario": f"{name}*",
                "data_type": "HYPOTHETICAL",
                "orders": res["estimated_orders"],
                "fixed_store_cost": res["estimated_fixed_cost"],
                "estimated_profit": res["estimated_profit"],
                "profit_delta": res["profit_delta"],
                "profit_per_order": res["estimated_profit_per_order"],
                "store_cost_saving_pct": cfg["store_cost_saving_pct"],
                "extra_rider_cost": cfg["extra_rider_cost"],
                "delivery_fee_change": cfg["delivery_fee_change"],
                "demand_change_pct": cfg["demand_change_pct"],
                "refund_reduction_pct": cfg["refund_reduction_pct"],
            }
        )

    if active_label not in [f"{k}*" for k in SCENARIO_PRESETS]:
        rows.append(
            {
                "scenario": active_label,
                "data_type": "HYPOTHETICAL",
                "orders": active_sim["estimated_orders"],
                "fixed_store_cost": active_sim["estimated_fixed_cost"],
                "estimated_profit": active_sim["estimated_profit"],
                "profit_delta": active_sim["profit_delta"],
                "profit_per_order": active_sim["estimated_profit_per_order"],
                "store_cost_saving_pct": None,
                "extra_rider_cost": None,
                "delivery_fee_change": None,
                "demand_change_pct": None,
                "refund_reduction_pct": None,
            }
        )
    return pd.DataFrame(rows)


def build_profit_bridge_ledger(
    sim: dict[str, Any],
    store_cost_saving_pct: float,
    extra_rider_cost_per_order: float,
    delivery_fee_change: float,
    demand_change_pct: float,
    refund_reduction_pct: float,
) -> pd.DataFrame:
    """Create a CFO-ready line-by-line financial reconciliation ledger for the Profit Bridge."""
    est_orders = sim["estimated_orders"]
    base_orders = sim["baseline_orders"]

    def _per_ord(val: float, denom: float) -> float:
        return (val / denom) if denom > 0 else 0.0

    rows = [
        {
            "step": "1. Actual Baseline Night Profit",
            "type": "ACTUAL",
            "amount": sim["baseline_profit"],
            "per_order": _per_ord(sim["baseline_profit"], base_orders),
            "explanation": (
                f"Verified refund-adjusted night profit across {int(round(base_orders)):,} post-launch orders "
                f"(00:00–04:00 IST, excl.)."
            ),
        },
        {
            "step": "2. Store Cost Savings",
            "type": "HYPOTHETICAL",
            "amount": sim["store_cost_savings"],
            "per_order": _per_ord(sim["store_cost_savings"], est_orders),
            "explanation": (
                f"Assumes {store_cost_saving_pct:.0f}% reduction in fixed night-store overhead "
                f"(baseline: {format_inr_exact(sim['baseline_fixed_cost'])})."
            ),
        },
        {
            "step": "3. Additional Rider Costs",
            "type": "HYPOTHETICAL",
            "amount": sim["additional_rider_cost"],
            "per_order": _per_ord(sim["additional_rider_cost"], est_orders),
            "explanation": (
                f"Assumes +₹{extra_rider_cost_per_order:.0f}/order extra rider payout for longer delivery "
                f"distances across {int(round(est_orders)):,} estimated orders."
            ),
        },
        {
            "step": "4. Delivery Fee / Cost Impact",
            "type": "HYPOTHETICAL",
            "amount": sim["delivery_fee_impact"],
            "per_order": _per_ord(sim["delivery_fee_impact"], est_orders),
            "explanation": (
                f"Assumes {delivery_fee_change:+.0f} ₹/order change in net delivery fee collected "
                f"or delivery cost subsidy."
            ),
        },
        {
            "step": "5a. Other: Demand Volume Effect",
            "type": "HYPOTHETICAL",
            "amount": sim["demand_volume_impact"],
            "per_order": _per_ord(sim["demand_volume_impact"], est_orders),
            "explanation": (
                f"Assumes {demand_change_pct:+.0f}% order volume change scaled by baseline post-refund "
                f"variable contribution."
            ),
        },
        {
            "step": "5b. Other: Refund Reduction Savings",
            "type": "HYPOTHETICAL",
            "amount": sim["refund_savings"],
            "per_order": _per_ord(sim["refund_savings"], est_orders),
            "explanation": (
                f"Assumes {refund_reduction_pct:.0f}% relative reduction in night refund revenue loss "
                f"(post-demand adjustment)."
            ),
        },
        {
            "step": "6. Final Hypothetical Shared Hub Profit",
            "type": "HYPOTHETICAL TOTAL",
            "amount": sim["estimated_profit"],
            "per_order": _per_ord(sim["estimated_profit"], est_orders),
            "explanation": (
                f"Reconciled planning estimate* (net change vs. baseline: "
                f"{format_inr_exact(sim['profit_delta'], show_plus=True)})."
            ),
        },
    ]
    return pd.DataFrame(rows)


def build_sensitivity_curve(
    city_night_df: pd.DataFrame,
    selected_city: str,
    extra_rider_cost_per_order: float,
    delivery_fee_change: float,
    demand_change_pct: float,
    refund_reduction_pct: float,
) -> pd.DataFrame:
    """Compute hypothetical profit across store-cost savings from 0% to 75% (5% steps)."""
    rows = []
    for saving_pct in range(0, 76, 5):
        res = simulate_shared_night_hub(
            city_night_df=city_night_df,
            selected_city=selected_city,
            store_cost_saving_pct=float(saving_pct),
            extra_rider_cost_per_order=extra_rider_cost_per_order,
            delivery_fee_change=delivery_fee_change,
            demand_change_pct=demand_change_pct,
            refund_reduction_pct=refund_reduction_pct,
        )
        rows.append(
            {
                "store_saving_pct": float(saving_pct),
                "estimated_profit": res["estimated_profit"],
                "profit_delta": res["profit_delta"],
                "estimated_profit_per_order": res["estimated_profit_per_order"],
            }
        )
    return pd.DataFrame(rows)


def generate_ai_insights(
    summary: dict[str, Any],
    city_night_df: pd.DataFrame,
    city_hour_df: pd.DataFrame,
    exp_df: pd.DataFrame,
    exp_econ_df: pd.DataFrame,
    night_day_df: pd.DataFrame,
    selected_city: str,
    hour_start: int,
    hour_end: int,
) -> list[dict[str, str]]:
    """Generate concise, evidence-based business recommendations from actual project metrics."""
    insights: list[dict[str, str]] = []

    day_profit = float(
        night_day_df.loc[night_day_df["period"].str.startswith("Day"), "total_profit"].iloc[0]
    )
    night_profit = float(
        night_day_df.loc[night_day_df["period"].str.startswith("Night"), "total_profit"].iloc[0]
    )
    control_rate = float(
        exp_df.loc[exp_df["experiment_group"] == "control", "orders_per_user"].iloc[0]
    )
    free_rate = float(
        exp_df.loc[exp_df["experiment_group"] == "free_delivery", "orders_per_user"].iloc[0]
    )
    lift_pct = ((free_rate - control_rate) / control_rate) * 100.0

    # Experiment variable contribution (apples-to-apples avoiding fixed-cost dilution distortion)
    ctrl_ec = exp_econ_df[exp_econ_df["experiment_group"] == "control"].iloc[0]
    free_ec = exp_econ_df[exp_econ_df["experiment_group"] == "free_delivery"].iloc[0]
    fee_gap = float(ctrl_ec["avg_delivery_fee"] - free_ec["avg_delivery_fee"])
    vc_gap = float(
        ctrl_ec["avg_var_contrib_post_refund"] - free_ec["avg_var_contrib_post_refund"]
    )

    # Worst and best night cities
    worst_city = city_night_df.sort_values("adjusted_profit_per_order").iloc[0]
    best_city = city_night_df.sort_values("adjusted_profit_per_order", ascending=False).iloc[0]

    # City-specific insight when filtered
    if selected_city != "All Cities":
        sc = city_night_df[city_night_df["city"] == selected_city].iloc[0]
        insights.append(
            {
                "priority": "FOCUS CITY",
                "evidence_type": "OBSERVED RESULT",
                "tone": "danger" if sc["adjusted_profit"] < 0 else "success",
                "title": f"{selected_city} Night Snapshot: Focus on Fixed-Cost Density",
                "evidence": (
                    f"{int(sc['night_orders']):,} night orders | "
                    f"{sc['avg_orders_per_store_night']:.1f} orders/store-night | "
                    f"Var. contrib. +{format_inr(sc['variable_contribution_per_order'], 2)}/order | "
                    f"Net adj. {format_inr(sc['adjusted_profit_per_order'], 2)}/order "
                    f"({format_inr(sc['adjusted_profit'])}) | "
                    f"On-time: {sc['on_time_rate']:.2f}% | Refund: {sc['refund_rate_pct']:.2f}%"
                ),
                "action": (
                    f"{selected_city} is positive on variable unit economics before fixed store overhead. "
                    f"Evaluate a controlled hub-consolidation pilot to raise orders per hub while "
                    f"monitoring on-time SLA and refund rate."
                ),
            }
        )

    # 1. Core fixed-cost finding (variable positive, net negative!)
    insights.append(
        {
            "priority": "CRITICAL",
            "evidence_type": "OBSERVED RESULT",
            "tone": "danger",
            "title": "Night Contribution Margin Is Variable-Positive but Fixed-Cost Negative",
            "evidence": (
                f"Variable contribution: +{format_inr(summary['night_variable_contrib_per_order'], 2)}/order "
                f"({format_inr_compact(summary['night_variable_contrib_total'])}) vs. "
                f"fixed night-store cost: {format_inr_compact(summary['night_fixed_store_cost_total'])} "
                f"({summary['enabled_stores']} stores × {summary['calendar_nights']} nights). "
                f"Pre-refund contribution (M3): {format_inr(summary['night_contrib_per_order_pre_refund'], 2)}/order; "
                f"refund-adjusted night profit: {format_inr(summary['night_contrib_per_order_post_refund'], 2)}/order "
                f"({format_inr(night_profit)})."
            ),
            "action": (
                "Do not shut down night demand blindly. Test a controlled Shared Night Fulfilment Hub pilot "
                "or staggered store hours during lower-density windows (02:00–04:00 IST, excl.) to reduce "
                "idle fixed store cost."
            ),
        }
    )

    # 2. City disparity
    insights.append(
        {
            "priority": "HIGH",
            "evidence_type": "OBSERVED RESULT",
            "tone": "warning",
            "title": f"City Profitability Gap: {worst_city['city']} Carries the Steepest Night Loss",
            "evidence": (
                f"{worst_city['city']} loses {format_inr(worst_city['adjusted_profit_per_order'], 2)}/order "
                f"({worst_city['avg_orders_per_store_night']:.1f} orders/store-night) vs. "
                f"{best_city['city']} at {format_inr(best_city['adjusted_profit_per_order'], 2)}/order "
                f"({best_city['avg_orders_per_store_night']:.1f} orders/store-night). "
                f"All 4 cities currently carry identical ₹5.15 L fixed night-store cost "
                f"(4 enabled stores × {summary['calendar_nights']} nights × ₹2,300)."
            ),
            "action": (
                "Match night-store capacity to city demand density instead of running 4 stores uniformly "
                "in every city. Prioritize low-density cities for hub-consolidation pilot evaluation."
            ),
        }
    )

    # 3. Free delivery experiment warning (explicitly non-causal on profit!)
    insights.append(
        {
            "priority": "EXPERIMENT",
            "evidence_type": "OBSERVED RESULT",
            "tone": "info",
            "title": f"Free Delivery Lifted Orders (+{lift_pct:.2f}%) — Did Not Prove Profitability",
            "evidence": (
                f"Assigned-user night orders rose from {control_rate:.4f} (control) to {free_rate:.4f} "
                f"(free delivery), a +{lift_pct:.2f}% lift. However, average delivery fee fell by "
                f"₹{fee_gap:.2f}/order while average GMV stayed flat (₹{free_ec['avg_gmv']:.2f} vs. "
                f"₹{ctrl_ec['avg_gmv']:.2f}). Post-refund variable contribution dropped ₹{vc_gap:.2f}/order "
                f"(₹{free_ec['avg_var_contrib_post_refund']:.2f} vs. ₹{ctrl_ec['avg_var_contrib_post_refund']:.2f})."
            ),
            "action": (
                "This experiment measured order activity only and does not establish that free delivery "
                "improves profit. Hold broad rollout and test minimum-order-value (MOV) thresholds before "
                "committing to permanent fee waivers."
            ),
        }
    )

    # 4. Refund rate gap
    refund_gap = summary["night_refund_rate_pct"] - summary["day_refund_rate_pct"]
    insights.append(
        {
            "priority": "HIGH",
            "evidence_type": "OBSERVED RESULT",
            "tone": "warning",
            "title": f"Night Refund Rate Runs +{refund_gap:.2f} pp Higher Than Day",
            "evidence": (
                f"Post-launch night refund rate is {summary['night_refund_rate_pct']:.2f}% of GMV vs. "
                f"{summary['day_refund_rate_pct']:.2f}% during day hours. Night refunds eroded "
                f"{format_inr(abs(summary['night_refund_revenue_impact']))} in post-launch revenue "
                f"(total refund impact across all 16 weeks: {format_inr(abs(summary['all_refund_revenue_impact']))})."
            ),
            "action": (
                "Audit root causes for 00:00–04:00 IST (excl.) refunds—such as SKU stockouts, missing items, "
                "and handling quality—and institute packing verification checklists for night shifts."
            ),
        }
    )

    # 5. Operational SLA headroom
    night_window = city_hour_df[city_hour_df["is_night"]]
    if not night_window.empty:
        peak_row = night_window.groupby("order_hour")["orders"].sum()
        h0_share = (
            peak_row.get(0, 0) / peak_row.sum() * 100.0 if peak_row.sum() > 0 else 0.0
        )
        h3_share = (
            peak_row.get(3, 0) / peak_row.sum() * 100.0 if peak_row.sum() > 0 else 0.0
        )
        demand_note = (
            f" 00:00–01:00 IST (excl.) drives {h0_share:.1f}% of night volume while "
            f"03:00–04:00 IST (excl.) drops to {h3_share:.1f}%."
        )
    else:
        demand_note = ""

    ontime_gap = summary["night_on_time_pct"] - summary["day_on_time_pct"]
    insights.append(
        {
            "priority": "OPPORTUNITY",
            "evidence_type": "OBSERVED RESULT",
            "tone": "success",
            "title": "Strong Night On-Time Delivery Creates Pilot Headroom",
            "evidence": (
                f"Night on-time delivery is {summary['night_on_time_pct']:.2f}% vs. "
                f"{summary['day_on_time_pct']:.2f}% during day hours (+{ontime_gap:.2f} pp advantage), "
                f"with an {summary['night_repeat_rate_pct']:.2f}% customer repeat rate.{demand_note}"
            ),
            "action": (
                "Use this SLA buffer cautiously to test wider catchment radii and order batching during "
                "00:00–02:00 IST (excl.) inside a controlled pilot—without assuming SLA will remain flat."
            ),
        }
    )

    # 6. Protect profitable day core
    if hour_start <= hour_end:
        insights.append(
            {
                "priority": "PROTECT",
                "evidence_type": "OBSERVED RESULT",
                "tone": "success",
                "title": "Protect the Profitable Day Business Funding Operations",
                "evidence": (
                    f"Day operations (04:00–24:00 IST, excl.) generated {format_inr_compact(day_profit)} "
                    f"({format_inr(day_profit)}) in refund-adjusted profit, absorbing the "
                    f"{format_inr_compact(abs(night_profit))} night loss."
                ),
                "action": (
                    "Ring-fence night pilot budgets and rider rosters so operational changes to late-night "
                    "economics do not dilute day-shift fulfilment capacity or margin."
                ),
            }
        )

    # 7. Clear separation of hypothetical estimate vs observed result
    insights.append(
        {
            "priority": "SIMULATION",
            "evidence_type": "HYPOTHETICAL ESTIMATE",
            "tone": "info",
            "title": "Shared Hub Break-Even Depends on Store Savings vs. Rider Cost",
            "evidence": (
                "Illustrative model output only (not an actual result): in the Shared Hub Simulator, "
                "cutting fixed store cost by ~46%–50% can offset losses only if extra rider cost stays "
                "under ~₹10.71/order (assuming flat demand, delivery fee, and refund rate)."
            ),
            "action": (
                "Treat all simulator numbers as planning sensitivities. Run a live, time-boxed hub pilot "
                "to measure actual rider distance cost, ETA impact, and refund changes before scaling."
            ),
        }
    )

    return insights
