import pandas as pd
import json

print("Loading M4 experiment datasets...")

orders = pd.read_csv("data/final_cleaned_orders.csv")

assignments = pd.read_csv("data/experiment_assignment.csv")

stores = pd.read_csv("data/stores.csv")

with open("data/cost_sheet.json", "r") as file:
    costs = json.load(file)

print("\nDATASETS LOADED SUCCESSFULLY!")

print("\nORDERS SHAPE:")
print(orders.shape)

print("\nASSIGNMENTS SHAPE:")
print(assignments.shape)

print("\nEXPERIMENT GROUP COUNTS:")
print(assignments["experiment_group"].value_counts())

print("\nORDER COLUMNS:")
print(orders.columns.tolist())
# ==========================================
# M4 STEP 3: PREPARE EXPERIMENT DATA
# ==========================================

# Convert assignment date
assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"]
)

# Convert order timestamp to IST
orders["created_at_IST"] = pd.to_datetime(
    orders["created_at_IST"]
)

# Extract order date and hour
orders["order_date"] = orders["created_at_IST"].dt.date
orders["order_hour"] = orders["created_at_IST"].dt.hour

# Identify night orders (12 AM to 4 AM)
orders["is_night"] = orders["order_hour"].isin([0, 1, 2, 3])

# Filter orders since launch
launch_date = pd.Timestamp("2026-09-28").date()

orders_since_launch = orders[
    orders["order_date"] >= launch_date
].copy()

# Keep only night orders
night_orders = orders_since_launch[
    orders_since_launch["is_night"]
].copy()

print("\nM4 DATA PREPARATION")
print("Orders since launch:", len(orders_since_launch))
print("Night orders since launch:", len(night_orders))
print("Unique night-order customers:", night_orders["customer_id"].nunique())
# ==========================================
# M4 STEP 4: CHECK ASSIGNMENT DATES
# ==========================================

print("\nASSIGNMENT DATE INFORMATION")

print("Assignment date type:")
print(assignments["assigned_at"].dtype)

print("First assignment:")
print(assignments["assigned_at"].min())

print("Last assignment:")
print(assignments["assigned_at"].max())

print("\nORDER DATE INFORMATION")

print("Order date type:")
print(orders["created_at_IST"].dtype)

print("First order:")
print(orders["created_at_IST"].min())

print("Last order:")
print(orders["created_at_IST"].max())
# ==========================================
# M4 STEP 5: EXPERIMENT PERFORMANCE
# ==========================================

# Merge experiment groups with night orders
experiment_orders = night_orders.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

# Count night orders for each experiment group
group_orders = (
    experiment_orders.groupby("experiment_group")
    .size()
    .rename("total_night_orders")
)

# Count all assigned users in each group
group_users = (
    assignments.groupby("experiment_group")["customer_id"]
    .nunique()
    .rename("assigned_users")
)

# Combine results
experiment_results = pd.concat(
    [group_users, group_orders],
    axis=1
).fillna(0)

# Calculate orders per assigned user
experiment_results["orders_per_user"] = (
    experiment_results["total_night_orders"]
    / experiment_results["assigned_users"]
)

print("\nM4 EXPERIMENT RESULTS")
print(experiment_results)
# ==========================================
# M4 STEP 6: CALCULATE PERCENTAGE LIFT
# ==========================================

control_rate = experiment_results.loc[
    "control", "orders_per_user"
]

free_delivery_rate = experiment_results.loc[
    "free_delivery", "orders_per_user"
]

percentage_lift = (
    (free_delivery_rate - control_rate)
    / control_rate
) * 100

print("\nM4 PERCENTAGE LIFT")
print("Control rate:", round(control_rate, 4))
print("Free delivery rate:", round(free_delivery_rate, 4))
print("Percentage lift:", round(percentage_lift, 2), "%")
# ==========================================
# M4 STEP 7: SAVE EXPERIMENT REPORT
# ==========================================

import os

os.makedirs("reports", exist_ok=True)

experiment_results["percentage_lift"] = 0.0
experiment_results.loc["free_delivery", "percentage_lift"] = round(
    percentage_lift, 2
)

experiment_results.to_csv(
    "reports/m4_experiment_results.csv"
)

print("\nM4 REPORT SAVED SUCCESSFULLY!")
print("File: reports/m4_experiment_results.csv")