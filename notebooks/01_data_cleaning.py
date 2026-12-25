import pandas as pd
import numpy as np

# Load original dataset
df = pd.read_csv("data/orders.csv")

# Check dataset size
print("Original rows:", len(df))
print("Original columns:", len(df.columns))

# Display first 5 rows
print(df.head())
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print("Column names:", df.columns.tolist())
print("\nMissing Values:")
print(df.isnull().sum())
# Check missing values
print("\nMissing Values Analysis")

missing = df.isnull().sum()

for column, count in missing.items():
    print(column, ":", count)
    # Check duplicate records

print("\nDuplicate Analysis")

exact_duplicates = df.duplicated().sum()

print("Exact duplicate rows:", exact_duplicates)

duplicate_order_ids = df["order_id"].duplicated().sum()

print("Duplicate order IDs:", duplicate_order_ids)
# Investigate duplicate order IDs

duplicate_rows = df[df["order_id"].duplicated(keep=False)]

print("\nDuplicate Order ID Details:")
print(duplicate_rows[
    ["order_id", "source_system", "city", "created_at", "status"]
].head(15))

print("\nSource System Count:")
print(duplicate_rows["source_system"].value_counts().to_string())
# City names analysis

print("\nCity Names Before Cleaning:")
print(df["city"].value_counts().to_string())
# Standardize city names

city_mapping = {
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

df["city"] = df["city"].str.strip().str.lower().map(city_mapping)

print("\nCity Names After Cleaning:")
print(df["city"].value_counts().to_string())
# Timestamp analysis

print("\nTimestamp Samples by Source:")

for source in df["source_system"].unique():
    print("\n", source)
    print(df.loc[df["source_system"] == source, "created_at"].head(5).to_string(index=False))

    # Convert timestamps into IST

app_mask = df["source_system"] == "app"
legacy_mask = df["source_system"] == "legacy_pos"

df["created_at_IST"] = pd.NaT

# App timestamps are already IST
df.loc[app_mask, "created_at_IST"] = pd.to_datetime(
    df.loc[app_mask, "created_at"]
)

# Legacy POS timestamps are UTC
df.loc[legacy_mask, "created_at_IST"] = (
    pd.to_datetime(
        df.loc[legacy_mask, "created_at"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
)

print("\nTimestamp Conversion Results:")
print(df[["source_system", "created_at", "created_at_IST"]].head(10))
# Order status analysis

print("\nOrder Status Count:")
print(df["status"].value_counts())

print("\nTest Order Count:")
print(df["is_test"].value_counts())
# Create cleaned delivered orders

cleaned_orders = df[
    (df["status"] == "DELIVERED") &
    (df["is_test"] == False)
].copy()

print("\nCleaned Delivered Orders:")
print("Total rows:", len(cleaned_orders))

print("\nStatus Count:")
print(cleaned_orders["status"].value_counts())

print("\nTest Orders:")
print(cleaned_orders["is_test"].sum())
# Save cleaned delivered orders

cleaned_orders.to_csv(
    "data/cleaned_delivered_orders.csv",
    index=False
)

print("\nCleaned dataset saved successfully!")
# Check duplicates in cleaned dataset

print("\nDuplicate Check After Filtering")

print(
    "Exact duplicate rows:",
    cleaned_orders.duplicated().sum()
)

print(
    "Duplicate order IDs:",
    cleaned_orders["order_id"].duplicated().sum()
)
# Investigate exact duplicate rows

exact_duplicate_data = cleaned_orders[
    cleaned_orders.duplicated(keep=False)
]

print("\nExact Duplicate Samples:")

print(
    exact_duplicate_data[
        ["order_id", "customer_id", "source_system",
         "city", "created_at", "status"]
    ].head(10).to_string(index=False)
)

print("\nDuplicate rows by source:")
print(
    exact_duplicate_data["source_system"]
    .value_counts()
    .to_string()
)
# Remove exact duplicate rows

before_count = len(cleaned_orders)

deduplicated_orders = cleaned_orders.drop_duplicates().copy()

after_count = len(deduplicated_orders)

removed_count = before_count - after_count

print("\nExact Duplicate Removal:")
print("Before:", before_count)
print("After:", after_count)
print("Duplicates removed:", removed_count)
deduplicated_orders.to_csv(
    "data/deduplicated_orders.csv",
    index=False
)

print("Deduplicated dataset saved successfully!")
# Check duplicate order IDs after exact duplicate removal

duplicate_ids = deduplicated_orders[
    deduplicated_orders["order_id"].duplicated(keep=False)
]

print("\nRemaining duplicate order IDs:")
print(duplicate_ids["order_id"].duplicated().sum())

print("\nSource system breakdown:")
print(duplicate_ids["source_system"].value_counts())
# Inspect repeated order IDs

print("\nSample duplicate order records:")

print(
    duplicate_ids[
        [
            "order_id",
            "customer_id",
            "store_id",
            "rider_id",
            "source_system",
            "city",
            "created_at",
            "created_at_IST",
            "gmv",
            "discount",
            "delivery_fee"
        ]
    ].head(20).to_string(index=False)
)
# Compare duplicate order IDs across source systems

sample_id = duplicate_ids["order_id"].iloc[0]

print("\nComparing order ID:", sample_id)

print(
    duplicate_ids[
        duplicate_ids["order_id"] == sample_id
    ][
        [
            "order_id",
            "customer_id",
            "store_id",
            "rider_id",
            "source_system",
            "created_at_IST",
            "gmv",
            "discount",
            "delivery_fee"
        ]
    ].to_string(index=False)
)
# Check whether duplicate IDs have matching order details

columns_to_compare = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_IST",
    "status",
    "gmv",
    "discount",
    "delivery_fee"
]

comparison = duplicate_ids.groupby("order_id")[columns_to_compare].nunique()

matching_orders = comparison.eq(1).all(axis=1)

print("\nCross-system duplicate investigation:")
print("Total duplicate order IDs:", len(comparison))
print("Matching order IDs:", matching_orders.sum())
print("Non-matching order IDs:", (~matching_orders).sum())
# Remove cross-system mirrored records

final_orders = deduplicated_orders.sort_values(
    by="source_system"
).drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

print("\nFinal Dataset:")
print("Rows before:", len(deduplicated_orders))
print("Rows after:", len(final_orders))
print("Records removed:", len(deduplicated_orders) - len(final_orders))

final_orders.to_csv(
    "data/final_cleaned_orders.csv",
    index=False
)

print("Final cleaned dataset saved successfully!")
print("\nFinal Dataset Verification:")
print("Total rows:", len(final_orders))
print("Duplicate order IDs:", final_orders["order_id"].duplicated().sum())
print("Duplicate exact rows:", final_orders.duplicated().sum())
print("Missing values:")
print(final_orders.isnull().sum())
# Extract refund records separately

refund_orders = df[
    (df["status"] == "REFUNDED") &
    (df["is_test"] == False)
].copy()

print("\nRefund Dataset:")
print("Total refund records:", len(refund_orders))

print("\nRefund amount summary:")
print(refund_orders[["gmv", "discount", "delivery_fee"]].describe())

refund_orders.to_csv(
    "data/refund_orders.csv",
    index=False
)

print("\nRefund dataset saved successfully!")
# Check refund links with delivered orders

refund_order_ids = set(refund_orders["order_id"])
delivered_order_ids = set(final_orders["order_id"])

matched_refunds = refund_order_ids.intersection(
    delivered_order_ids
)

unmatched_refunds = refund_order_ids - delivered_order_ids

print("\nRefund Link Verification:")
print("Total refund records:", len(refund_orders))
print("Matched refund orders:", len(matched_refunds))
print("Unmatched refund orders:", len(unmatched_refunds))
print("\nSample refund records:")

print(
    refund_orders[
        ["order_id", "customer_id", "status", "gmv", "created_at"]
    ].head(10).to_string(index=False)
)

print("\nDuplicate refund IDs:")
print(refund_orders["order_id"].duplicated().sum())
# Extract original order IDs from refund records

refund_orders["original_order_id"] = (
    refund_orders["order_id"].str.replace(r"-R$", "", regex=True)
)

# Match refunds with delivered orders

delivered_order_ids = set(final_orders["order_id"])

matched_refunds = refund_orders[
    refund_orders["original_order_id"].isin(delivered_order_ids)
]

unmatched_refunds = refund_orders[
    ~refund_orders["original_order_id"].isin(delivered_order_ids)
]

print("\nCorrected Refund Link Verification:")
print("Total refund records:", len(refund_orders))
print("Matched refund records:", len(matched_refunds))
print("Unmatched refund records:", len(unmatched_refunds))
print("\nDate Range Verification:")
print("Earliest order:", final_orders["created_at_IST"].min())
print("Latest order:", final_orders["created_at_IST"].max())

print("\nRefund date range:")
print("Earliest refund:", refund_orders["created_at"].min())
print("Latest refund:", refund_orders["created_at"].max())
# Check invalid numeric values

print("\nInvalid Value Checks:")

print("Negative GMV in delivered orders:",
      (final_orders["gmv"] < 0).sum())

print("Negative discounts:",
      (final_orders["discount"] < 0).sum())

print("Negative delivery fees:",
      (final_orders["delivery_fee"] < 0).sum())

print("Non-positive promised minutes:",
      (final_orders["promised_minutes"] <= 0).sum())

print("Non-positive delivered minutes:",
      (final_orders["delivered_minutes"] <= 0).sum())
      # Final dataset saving

final_orders.to_csv(
    "data/final_cleaned_orders.csv",
    index=False
)

refund_orders.to_csv(
    "data/refund_orders.csv",
    index=False
)

print("\nM1 Data Cleaning Completed!")
print("Final delivered orders:", len(final_orders))
print("Final refund records:", len(refund_orders))
print("Both datasets saved successfully!")