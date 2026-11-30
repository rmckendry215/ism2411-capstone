"""
ISM2411 Capstone — Retail Store Sales Analysis
Author: Randall McKendry
Date: November 30, 2026

Business Questions:
1.
2.
3.

AI Disclosure: I used Codex for help with Python syntax.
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

# Removed the duplicates so the same sale is not counted twice.
df = df.drop_duplicates()

print("Clean shape:", df.shape)
print(df.isnull().sum())
print(df["product_category"].value_counts())
