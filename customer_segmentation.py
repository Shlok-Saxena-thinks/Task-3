import pandas as pd

# Load sales dataset
df = pd.read_csv("sales_data.csv")

# Convert Order_Date to proper date format
df["Order_Date"] = pd.to_datetime(df["Order_Date"])

# Set analysis date as one day after the latest order
analysis_date = df["Order_Date"].max() + pd.Timedelta(days=1)

# Create customer-level RFM table
customer_segments = df.groupby("Customer_ID").agg(
    Recency=("Order_Date", lambda x: (analysis_date - x.max()).days),
    Frequency=("Order_ID", "nunique"),
    Monetary=("Total_Sales", "sum")
).reset_index()

# Assign customer segments using business rules
# Calculate thresholds
high_monetary = customer_segments["Monetary"].quantile(0.75)
median_monetary = customer_segments["Monetary"].median()
median_recency = customer_segments["Recency"].median()

# Assign customer segments
def assign_segment(row):
    if row["Monetary"] >= high_monetary:
        return "High Value"

    elif row["Frequency"] >= 2:
        return "Loyal"

    elif row["Recency"] <= median_recency and row["Monetary"] >= median_monetary:
        return "Promising"

    else:
        return "Occasional"

customer_segments["Segment"] = customer_segments.apply(
    assign_segment,
    axis=1
)

# Save the new segmented customer dataset
customer_segments.to_csv(
    "customer_segments.csv",
    index=False
)

print("Customer segmentation completed!")
print(customer_segments.head())
print("\nSegment Distribution:")
print(customer_segments["Segment"].value_counts())