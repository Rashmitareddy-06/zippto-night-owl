import pandas as pd
import json

# Load cleaned orders
orders = pd.read_csv("data/final_cleaned_orders.csv")

# Load rider cost data
rider_cost = pd.read_csv("data/cost_rider_by_hour.csv")

# Load cost sheet
with open("data/cost_sheet.json", "r") as file:
    costs = json.load(file)

print("Orders Shape:", orders.shape)
print("\nOrder Columns:")
print(orders.columns.tolist())

print("\nRider Cost Columns:")
print(rider_cost.columns.tolist())

print("\nRider Cost Sample:")
print(rider_cost.head())

print("\nCost Sheet:")
print(costs)
# Display dataset structure

print("\nORDER DATA:")
print(orders.head(3).to_string())

print("\nRIDER COST DATA:")
print(rider_cost.head(10).to_string())

print("\nCOST SHEET:")
print(costs)
# Load store details
stores = pd.read_csv("data/stores.csv")

print("\nORDER COLUMNS:")
print(orders.columns.tolist())

print("\nORDER SAMPLE:")
print(orders.head(3).to_string(index=False))

print("\nSTORE COLUMNS:")
print(stores.columns.tolist())

print("\nSTORE SAMPLE:")
print(stores.head(10).to_string(index=False))

# M2 - Unit Economics Calculation

# Convert order timestamp
orders["created_at_IST"] = pd.to_datetime(
    orders["created_at_IST"]
)

# Extract hour and date
orders["order_hour"] = orders["created_at_IST"].dt.hour
orders["order_date"] = orders["created_at_IST"].dt.date

# Identify night orders (12 AM to 4 AM)
orders["is_night"] = orders["order_hour"] < 4

# Merge store information
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Merge hourly rider costs
orders = orders.merge(
    rider_cost,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

# Calculate net revenue
orders["net_revenue"] = (
    (orders["gmv"] - orders["discount"])
    * costs["gross_margin_on_goods"]
    + orders["delivery_fee"]
)

# Packaging cost
orders["packaging_cost"] = costs["packaging_cost_per_order"]

# Calculate night store cost allocation
launch_date = pd.Timestamp("2026-09-28").date()

night_mask = (
    orders["is_night"]
    & (orders["order_date"] >= launch_date)
    & (orders["night_enabled"] == True)
)

night_orders = orders.loc[night_mask].copy()

night_orders["night_store_cost"] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / night_orders.groupby(
        ["store_id", "order_date"]
    )["order_id"].transform("count")
)

orders["night_store_cost"] = 0.0

orders.loc[
    night_orders.index,
    "night_store_cost"
] = night_orders["night_store_cost"]

# Calculate total cost and profit
orders["total_cost"] = (
    orders["rider_cost_per_order"]
    + orders["packaging_cost"]
    + orders["night_store_cost"]
)

orders["order_profit"] = (
    orders["net_revenue"] - orders["total_cost"]
)

# Save results
orders.to_csv(
    "data/order_level_unit_economics.csv",
    index=False
)

print("\nM2 Unit Economics Results:")
print("Total orders:", len(orders))
print("Average net revenue:", round(orders["net_revenue"].mean(), 2))
print("Average order profit:", round(orders["order_profit"].mean(), 2))
print("Total order profit:", round(orders["order_profit"].sum(), 2))

print("\nOrder-level unit economics saved successfully!")

# Night vs Day Profitability

orders["period"] = orders["is_night"].map({
    True: "Night (12 AM - 4 AM)",
    False: "Day (4 AM - 12 AM)"
})

profit_summary = orders.groupby("period").agg(
    total_orders=("order_id", "count"),
    avg_revenue=("net_revenue", "mean"),
    avg_rider_cost=("rider_cost_per_order", "mean"),
    avg_order_profit=("order_profit", "mean"),
    total_profit=("order_profit", "sum")
).round(2)

print("\nNIGHT VS DAY PROFITABILITY:")
print(profit_summary)

profit_summary.to_csv(
    "reports/night_vs_day_profitability.csv"
)

print("\nNight vs Day report saved!")
# City-wise Profitability

city_summary = orders.groupby("city").agg(
    total_orders=("order_id", "count"),
    avg_net_revenue=("net_revenue", "mean"),
    avg_order_profit=("order_profit", "mean"),
    total_profit=("order_profit", "sum")
).round(2)

print("\nCITY-WISE PROFITABILITY:")
print(city_summary)

city_summary.to_csv(
    "reports/city_wise_profitability.csv"
)

print("\nCity-wise report saved!")
# Hour-wise Profitability

hour_summary = orders.groupby("order_hour").agg(
    total_orders=("order_id", "count"),
    avg_net_revenue=("net_revenue", "mean"),
    avg_order_profit=("order_profit", "mean"),
    total_profit=("order_profit", "sum")
).round(2)

print("\nHOUR-WISE PROFITABILITY:")
print(hour_summary)

hour_summary.to_csv(
    "reports/hour_wise_profitability.csv"
)

print("\nHour-wise report saved!")
# Refund Impact Analysis

refunds = pd.read_csv("data/refund_orders.csv")

# Extract original order ID
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Aggregate multiple refunds for the same order
refund_summary = refunds.groupby("original_order_id").agg(
    refund_gmv=("gmv", "sum"),
    refund_discount=("discount", "sum"),
    refund_delivery_fee=("delivery_fee", "sum")
).reset_index()

# Calculate platform revenue adjustment
refund_summary["refund_revenue_impact"] = (
    (refund_summary["refund_gmv"] - refund_summary["refund_discount"])
    * costs["gross_margin_on_goods"]
    + refund_summary["refund_delivery_fee"]
)

# Merge refund impact with original orders
orders = orders.merge(
    refund_summary[["original_order_id", "refund_revenue_impact"]],
    left_on="order_id",
    right_on="original_order_id",
    how="left"
)

orders["refund_revenue_impact"] = (
    orders["refund_revenue_impact"].fillna(0)
)

# Calculate adjusted profit
orders["adjusted_order_profit"] = (
    orders["order_profit"] + orders["refund_revenue_impact"]
)

print("\nREFUND IMPACT RESULTS:")
print("Unique refunded orders:", len(refund_summary))
print("Total refund revenue impact:",
      round(refund_summary["refund_revenue_impact"].sum(), 2))
print("Original total profit:", round(orders["order_profit"].sum(), 2))
print("Adjusted total profit:",
      round(orders["adjusted_order_profit"].sum(), 2))

orders.to_csv(
    "data/final_unit_economics_with_refunds.csv",
    index=False
)

print("\nRefund-adjusted unit economics saved!")
# Updated Reports After Refund Adjustment

# Night vs Day
night_day = orders.groupby("period").agg(
    total_orders=("order_id", "count"),
    total_profit=("adjusted_order_profit", "sum"),
    avg_profit=("adjusted_order_profit", "mean")
).round(2)

night_day.to_csv("reports/night_vs_day_final.csv")

# City-wise
city_final = orders.groupby("city").agg(
    total_orders=("order_id", "count"),
    total_profit=("adjusted_order_profit", "sum"),
    avg_profit=("adjusted_order_profit", "mean")
).round(2)

city_final.to_csv("reports/city_wise_final.csv")

# Hour-wise
hour_final = orders.groupby("order_hour").agg(
    total_orders=("order_id", "count"),
    total_profit=("adjusted_order_profit", "sum"),
    avg_profit=("adjusted_order_profit", "mean")
).round(2)

hour_final.to_csv("reports/hour_wise_final.csv")

print("\nREFUND-ADJUSTED NIGHT VS DAY:")
print(night_day)

print("\nREFUND-ADJUSTED CITY:")
print(city_final)

print("\nREFUND-ADJUSTED HOUR:")
print(hour_final)

print("\nAll three final reports saved!")