
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

# ---------------- TITLE ----------------
st.title("🌙 Zippto Night Owl")
st.subheader("Are late-night orders making or losing money?")
st.caption("Business Performance Dashboard | M1 to M4 Analysis")

# ---------------- LOAD REPORTS ----------------
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

@st.cache_data
def load_data(filename):
    return pd.read_csv(REPORT_DIR / filename)

city = load_data("city_wise_final.csv")
hour = load_data("hour_wise_final.csv")
night_day = load_data("night_vs_day_final.csv")
experiment = load_data("m4_experiment_results.csv")
gmv = load_data("m3_q2_net_gmv_by_city.csv")
contribution = load_data("m3_q7_night_contribution_by_city.csv")

# ---------------- DASHBOARD FILTERS ----------------
st.divider()
st.header("🎛️ Dashboard Filters")

col1, col2 = st.columns(2)

with col1:
    selected_city = st.selectbox(
        "Select City",
        ["All Cities"] + sorted(city["city"].unique().tolist())
    )

with col2:
    start_hour, end_hour = st.columns(2)

with start_hour:
    hour_start = st.selectbox(
        "Starting Hour (IST)",
        options=list(range(24)),
        index=0,
        format_func=lambda x: f"{x:02d}:00"
    )

with end_hour:
    hour_end = st.selectbox(
        "Ending Hour (IST)",
        options=list(range(24)),
        index=23,
        format_func=lambda x: f"{x:02d}:00"
    )

if hour_start > hour_end:
    st.warning("Starting hour cannot be greater than ending hour.")
    hour_filtered = hour.iloc[0:0].copy()
else:
    hour_filtered = hour[
        (hour["order_hour"] >= hour_start) &
        (hour["order_hour"] <= hour_end)


    ]

# Apply filters
if selected_city == "All Cities":
    city_filtered = city.copy()
    contribution_filtered = contribution.copy()
else:
    city_filtered = city[city["city"] == selected_city]
    contribution_filtered = contribution[
        contribution["city"] == selected_city
    ]




# ---------------- KPI METRICS ----------------
total_orders = int(night_day["total_orders"].sum())
day_profit = float(night_day.loc[
    night_day["period"].str.startswith("Day"), "total_profit"
].iloc[0])
night_profit = float(night_day.loc[
    night_day["period"].str.startswith("Night"), "total_profit"
].iloc[0])

control_rate = float(experiment.loc[
    experiment["experiment_group"] == "control",
    "orders_per_user"
].iloc[0])

free_rate = float(experiment.loc[
    experiment["experiment_group"] == "free_delivery",
    "orders_per_user"
].iloc[0])

lift = ((free_rate - control_rate) / control_rate) * 100

st.divider()
st.header("📊 Overall Business Performance")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Delivered Orders", f"{total_orders:,}")
c2.metric("Day Profit", f"₹{day_profit:,.0f}")
c3.metric("Night Profit", f"₹{night_profit:,.0f}")
c4.metric("Free Delivery Lift", f"{lift:.2f}%")

# ---------------- NIGHT VS DAY ----------------
st.divider()
st.header("🌞 Day vs 🌙 Night Profitability")

fig1 = px.bar(
    night_day,
    x="period",
    y="total_profit",
    color="period",
    title="Total Profit: Day vs Night",
    labels={"period": "Period", "total_profit": "Profit (₹)"}
)
st.plotly_chart(fig1, use_container_width=True)

# ---------------- CITY ANALYSIS ----------------
st.divider()
st.header("🏙️ City-wise Profitability")

fig2 = px.bar(
    city_filtered,
    x="city",
    y="total_profit",
    color="city",
    title="Profit by City",
    labels={"city": "City", "total_profit": "Profit (₹)"}
)
st.plotly_chart(fig2, use_container_width=True)

st.dataframe(city_filtered, use_container_width=True)

# ---------------- HOURLY ANALYSIS ----------------
st.divider()
st.header("🕒 Hour-wise Profitability")

fig3 = px.line(
    hour_filtered,
    x="order_hour",
    y="total_profit",
    markers=True,
    title="Profit Trend by Order Hour",
    labels={"order_hour": "Hour (IST)", "total_profit": "Profit (₹)"}
)
fig3.add_hline(y=0, line_dash="dash")
st.plotly_chart(fig3, use_container_width=True)

# ---------------- EXPERIMENT ----------------
st.divider()
st.header("🧪 Free Delivery vs Control Experiment")

st.dataframe(experiment, use_container_width=True)

fig4 = px.bar(
    experiment,
    x="experiment_group",
    y="orders_per_user",
    color="experiment_group",
    title="Night Orders per Assigned Customer",
    labels={
        "experiment_group": "Experiment Group",
        "orders_per_user": "Orders per User"
    }
)
st.plotly_chart(fig4, use_container_width=True)

# ---------------- CITY NIGHT CONTRIBUTION ----------------
st.divider()
st.header("🌙 Night Contribution by City")

fig5 = px.bar(
    contribution_filtered,
    x="city",
    y="variable_contribution",
    color="city",
    title="Night Variable Contribution by City",
    labels={
        "city": "City",
        "variable_contribution": "Contribution (₹)"
    }
)
st.plotly_chart(fig5, use_container_width=True)

# ---------------- BUSINESS INSIGHT ----------------
st.divider()
st.header("💡 Key Business Insights")

st.warning(
    "Night orders are currently loss-making. "
    "Total night profit is negative even after refund adjustment."
)

st.info(
    f"Free delivery group recorded a {lift:.2f}% higher "
    "night-order rate per assigned customer than the control group. "
    "Higher order activity does not automatically mean higher profit."
)

st.success("Dashboard loaded successfully!")
