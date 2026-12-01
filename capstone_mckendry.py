"""
ISM2411 Capstone — Retail Store Sales Analysis
Author: Randall McKendry
Date: November 30, 2026

Business Questions:
1. Which months have the highest sales revenue, and by how much?
2. How does average order size differ between Corporate and Consumer customers?
3. How does revenue change from quarter to quarter?

AI Disclosure: I used Codex for help with Python syntax and debugging. 
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- 1. File Start : Loading project infrastructure ---

DATA_FILE = "data/capstone_retail.csv"

df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# Data quality issues:
# There are 16 missing dates, 134 missing regions, and 107 missing quantities.
# Unit prices are stored as text instead of numbers.
# Some product categories are spelled incorrectly.
# Some quantities are unrealistic, such as 9999.
# Some dates have different formats, and there are duplicate rows and negative prices.

# --- 2. Cleaning everything up ---

# Fix the column names so they are easier to use.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove missing and invalid dates because we need to know when the sale happened.
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
df = df.dropna(subset=["order_date"])

# Converting prices into numbers so we can calculate the revenue.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False).astype(float)

# Make separate returns because they are not regular sales.
returns = df[df["unit_price"] < 0]
df = df[df["unit_price"] >= 0]

# Remove 9999 because it is not a realistic order quantity.
df = df[df["quantity_sold"] != 9999]

# Fill missing quantities with the median so we can keep those orders.
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix spelling, capitalization, and spacing in the product categories.
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace({"Electronix": "Electronics", "Furnitu Re": "Furniture"})

# Label the missing customer parts as unknown.
df["customer_segment"] = df["customer_segment"].fillna("Unknown")

# Label missing regions as unknown.
df["region"] = df["region"].fillna("Unknown")

# Removed the duplicates so the same sale is not counted twice.
df = df.drop_duplicates()

print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df["product_category"].value_counts())

# --- 3. The derived columns ---

df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# --- 4. Summary and Description ---

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# --- 5. Business Question #1 ---

# Which months have the highest sales revenue, and by how much?

monthly = df.groupby("month")["revenue"].sum().reset_index()

print(monthly)
print("Monthly average:", monthly["revenue"].mean())

plt.plot(monthly["month"], monthly["revenue"], marker="o")
plt.title("Monthly Sales Revenue")
plt.xlabel("Month")
plt.ylabel("Total Revenue ($)")
plt.xticks(range(1, 13))
plt.tight_layout()
plt.savefig("charts/q1_monthly_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()

# December had the highest revenue at $216,243.15, which was about 28% higher than the monthly average.

# --- 6. Business Question #2 ---

# How does average order size differ between Corporate and Consumer customers?

customers = df[(df["customer_segment"] == "Corporate") | (df["customer_segment"] == "Consumer")]

average_order = customers.groupby("customer_segment")["revenue"].mean().reset_index()

print(average_order)

plt.bar(average_order["customer_segment"], average_order["revenue"])
plt.title("Average Order Value by Customer Segment")
plt.xlabel("Customer Segment")
plt.ylabel("Average Order Value ($)")
plt.tight_layout()
plt.savefig("charts/q2_average_order.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()

# The Corporate Customers had a higher average order value of $648.67 compared to Consumer customers at $317.53.

# --- 7. Business Question #3 ---

# How does revenue change from quarter to quarter?

quarterly = df.groupby("quarter")["revenue"].sum().reset_index()

print(quarterly)

plt.bar(quarterly["quarter"], quarterly["revenue"])
plt.title("Quarterly Sales Revenue")
plt.xlabel("Quarter")
plt.ylabel("Total Revenue ($)")
plt.xticks([1, 2, 3, 4])
plt.tight_layout()
plt.savefig("charts/q3_quarterly_revenue.png", dpi=150, bbox_inches="tight")
plt.show()
plt.close()

# The biggest change in revenue was between quarters 3 and 4, when revenue increased by $127,081.21.

# The Charts should be in the "charts" folder when I run the python file at this point. 

# --- 8. Save the clean data ---

df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
