
import pandas as pd
import json
from pathlib import Path

# ==========================================
# M3 - ANSWERING 12 BUSINESS QUESTIONS
# ==========================================

print("Loading project datasets...")

# Load datasets
orders = pd.read_csv("data/final_cleaned_orders.csv")
refunds = pd.read_csv("data/refund_orders.csv")
stores = pd.read_csv("data/stores.csv")
rider_cost = pd.read_csv("data/cost_rider_by_hour.csv")
assignment = pd.read_csv("data/experiment_assignment.csv")
raw_orders = pd.read_csv("data/orders.csv")

with open("data/cost_sheet.json", "r") as file:
    costs = json.load(file)

# Create reports folder if needed
Path("reports").mkdir(exist_ok=True)

# ==========================================
# COMMON DATA PREPARATION
# ==========================================

orders["created_at_IST"] = pd.to_datetime(orders["created_at_IST"])
orders["order_date"] = orders["created_at_IST"].dt.date
orders["order_hour"] = orders["created_at_IST"].dt.hour

launch_date = pd.Timestamp("2026-09-28").date()

# Orders since launch
since_launch = orders[
    orders["order_date"] >= launch_date
].copy()

since_launch["is_night"] = since_launch["order_hour"] < 4

# Merge store details
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Merge rider costs
orders = orders.merge(
    rider_cost,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

# Calculate platform net revenue
orders["net_revenue"] = (
    (orders["gmv"] - orders["discount"])
    * costs["gross_margin_on_goods"]
    + orders["delivery_fee"]
)

orders["packaging_cost"] = costs["packaging_cost_per_order"]

# Prepare post-launch orders with costs
since_launch = orders[
    orders["order_date"] >= launch_date
].copy()

since_launch["is_night"] = since_launch["order_hour"] < 4

# ==========================================
# REFUND LINKING
# ==========================================

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Link each refund to its original delivered order
original_lookup = orders[
    ["order_id", "city", "order_date", "order_hour"]
].drop_duplicates("order_id")

refunds = refunds.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

# Keep refunds belonging to orders since launch
refunds = refunds[
    refunds["order_date"] >= launch_date
].copy()

# ==========================================
# Q1. DELIVERED ORDERS AFTER CLEANING
# ==========================================

q1 = len(orders)

print("\nQ1. CLEANED DELIVERED ORDERS")
print(q1)

# ==========================================
# Q2. NET GMV BY CITY SINCE LAUNCH
# ==========================================

city_gmv = since_launch.groupby("city")["gmv"].sum()

city_refunds = refunds.groupby("city_original")["gmv"].sum()

q2 = city_gmv.add(city_refunds, fill_value=0).sort_values(
    ascending=False
)

print("\nQ2. NET GMV BY CITY")
print(q2.round(2))

# ==========================================
# Q3. NIGHT ORDER SHARE
# ==========================================

night_orders = since_launch[since_launch["is_night"]]
day_orders = since_launch[~since_launch["is_night"]]

q3 = len(night_orders) / len(since_launch) * 100

print("\nQ3. NIGHT ORDER SHARE")
print(round(q3, 2), "%")

# ==========================================
# Q4. AVERAGE ORDER VALUE
# ==========================================

q4_night = night_orders["gmv"].mean()
q4_day = day_orders["gmv"].mean()

print("\nQ4. AVERAGE GMV")
print("Night:", round(q4_night, 2))
print("Day:", round(q4_day, 2))

# ==========================================
# Q5. ON-TIME DELIVERY PERCENTAGE
# ==========================================

night_on_time = (
    night_orders["delivered_minutes"]
    <= night_orders["promised_minutes"]
).mean() * 100

day_on_time = (
    day_orders["delivered_minutes"]
    <= day_orders["promised_minutes"]
).mean() * 100

print("\nQ5. ON-TIME DELIVERY")
print("Night:", round(night_on_time, 2), "%")
print("Day:", round(day_on_time, 2), "%")

# ==========================================
# Q6. CONTRIBUTION MARGIN PER ORDER
# INCLUDING ZERO-ORDER STORE-NIGHTS
# ==========================================

night_store_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

# Find all calendar nights from launch through
# the last delivered order date
last_order_date = since_launch["order_date"].max()
print("First analysis date:", since_launch["order_date"].min())
print("Last analysis date:", since_launch["order_date"].max())


all_nights = pd.date_range(
    start=launch_date,
    end=last_order_date,
    freq="D"
).date
print("Total calendar nights:", len(all_nights))


# All enabled stores, including those with zero orders
enabled_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1"]
    )
][["store_id", "city"]].drop_duplicates()
print("Enabled stores:", len(enabled_stores))

# Every enabled store x every calendar night
store_nights = pd.MultiIndex.from_product(
    [enabled_stores["store_id"], all_nights],
    names=["store_id", "order_date"]
).to_frame(index=False)

# Count actual orders per store-night
actual_night_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

store_nights = store_nights.merge(
    actual_night_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["night_order_count"] = (
    store_nights["night_order_count"].fillna(0)
)

# Calculate cost for every store-night
# This includes store-nights with zero orders
store_nights["fixed_cost"] = night_store_cost

total_night_store_cost = store_nights["fixed_cost"].sum()

# Night contribution before fixed store costs
night_variable_contribution = (
    night_orders["net_revenue"]
    - night_orders["rider_cost_per_order"]
    - night_orders["packaging_cost"]
).sum()

# Include all fixed night-store costs
night_total_contribution = (
    night_variable_contribution - total_night_store_cost
)

q6_night = night_total_contribution / len(night_orders)

# Day contribution has no night-store fixed cost
day_total_contribution = (
    day_orders["net_revenue"]
    - day_orders["rider_cost_per_order"]
    - day_orders["packaging_cost"]
).sum()

q6_day = day_total_contribution / len(day_orders)

print("\nQ6. CONTRIBUTION MARGIN PER ORDER")
print("Night:", round(q6_night, 2))
print("Day:", round(q6_day, 2))
print("Total enabled store-nights:", len(store_nights))
print("Night-store fixed cost:", round(total_night_store_cost, 2))
print(
    "Zero-order store-nights:",
    int((store_nights["night_order_count"] == 0).sum())
)

# ==========================================
# Q7. CITY WITH MOST NEGATIVE NIGHT MARGIN
# ==========================================

# City-wise variable contribution
city_night = (
    night_orders.groupby("city")
    .agg(
        night_orders=("order_id", "count"),
        variable_contribution=(
            "net_revenue",
            "sum"
        )
    )
)

# Subtract rider and packaging costs
city_variable_costs = (
    night_orders.groupby("city")[
        ["rider_cost_per_order", "packaging_cost"]
    ].sum().sum(axis=1)
)

city_night["variable_contribution"] -= city_variable_costs

# Add all enabled store-night fixed costs by city
city_store_cost = (
    store_nights.merge(
        enabled_stores,
        on="store_id",
        how="left"
    )
    .groupby("city")["fixed_cost"]
    .sum()
)

city_night["fixed_store_cost"] = (
    city_store_cost.reindex(city_night.index).fillna(0)
)

city_night["total_contribution"] = (
    city_night["variable_contribution"]
    - city_night["fixed_store_cost"]
)

city_night["contribution_per_order"] = (
    city_night["total_contribution"]
    / city_night["night_orders"]
)

q7 = city_night["contribution_per_order"].idxmin()

print("\nQ7. MOST NEGATIVE NIGHT CONTRIBUTION CITY")
print(city_night.sort_values("contribution_per_order"))
print("Answer:", q7)

# ==========================================
# Q8. NIGHT REPEAT RATE
# ==========================================

night_customer_counts = (
    night_orders.groupby("customer_id")["order_id"]
    .count()
)

customers_with_night_orders = len(night_customer_counts)

repeat_customers = (
    night_customer_counts >= 2
).sum()

q8 = repeat_customers / customers_with_night_orders * 100

print("\nQ8. NIGHT REPEAT RATE")
print("Night customers:", customers_with_night_orders)
print("Repeat customers:", repeat_customers)
print("Repeat rate:", round(q8, 2), "%")

# ==========================================
# Q9. REFUND RATE NIGHT VS DAY
# ==========================================

refunds["is_night"] = refunds["order_hour"] < 4

night_refund_gmv = abs(
    refunds.loc[refunds["is_night"], "gmv"].sum()
)

day_refund_gmv = abs(
    refunds.loc[~refunds["is_night"], "gmv"].sum()
)

night_gmv = night_orders["gmv"].sum()
day_gmv = day_orders["gmv"].sum()

q9_night = night_refund_gmv / night_gmv * 100
q9_day = day_refund_gmv / day_gmv * 100

print("\nQ9. REFUND RATE")
print("Night:", round(q9_night, 2), "%")
print("Day:", round(q9_day, 2), "%")

# ==========================================
# Q10. DUPLICATE ORDER ROWS REMOVED
# ==========================================

exact_duplicates_removed = 2006
mirrored_duplicates_removed = 1455

q10 = (
    exact_duplicates_removed
    + mirrored_duplicates_removed
)

print("\nQ10. DUPLICATE ROWS REMOVED")
print("Exact duplicates:", exact_duplicates_removed)
print("Mirrored duplicates:", mirrored_duplicates_removed)
print("Total:", q10)

# ==========================================
# Q11. RAW ROWS WITH UTC TIMESTAMPS
# ==========================================

q11 = (
    raw_orders["created_at"]
    .astype(str)
    .str.endswith("Z")
    .sum()
)

print("\nQ11. RAW UTC TIMESTAMP ROWS")
print(q11)

# ==========================================
# Q12. FREE DELIVERY EXPERIMENT
# ==========================================

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
).dt.date

# Count night orders per assigned customer
customer_night_orders = (
    night_orders.groupby("customer_id")["order_id"]
    .count()
    .reset_index(name="night_orders")
)

# Include assigned customers with zero night orders
experiment = assignment.merge(
    customer_night_orders,
    on="customer_id",
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

# Calculate orders per assigned user
experiment_summary = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    total_night_orders=("night_orders", "sum")
)

experiment_summary["orders_per_assigned_user"] = (
    experiment_summary["total_night_orders"]
    / experiment_summary["assigned_users"]
)

free_rate = experiment_summary.loc[
    "free_delivery", "orders_per_assigned_user"
]

control_rate = experiment_summary.loc[
    "control", "orders_per_assigned_user"
]

q12_lift = (free_rate - control_rate) / control_rate * 100

print("\nQ12. FREE DELIVERY EXPERIMENT")
print(experiment_summary.round(4))
print("Percentage lift:", round(q12_lift, 2), "%")

# ==========================================
# SAVE M3 REPORTS
# ==========================================

city_gmv.rename("net_gmv").to_csv(
    "reports/m3_q2_net_gmv_by_city.csv"
)

city_night.to_csv(
    "reports/m3_q7_night_contribution_by_city.csv"
)

experiment_summary.to_csv(
    "reports/m3_q12_experiment_results.csv"
)

print("\nM3 ANALYSIS COMPLETED!")
print("Reports saved in the reports folder.")
