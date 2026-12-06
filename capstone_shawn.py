"""
ISM2411 Capstone — capstone_finance.csv Analysis
Author: Shawn Tran
Date:   12-6-2026

Business Questions:

1. Which region has the most loans
2. Which industry borrows out most money
3. Which loan status is the most common

"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────

DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE)

print("Raw data shape:", df.shape)
print(df.head())
print(df.info())
print("\nMissing values:")
print(df.isnull().sum())


# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Fix column names so they are easier to work with
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Fix the dates and remove rows that have bad or missing dates
#  dates are needed if we want to look at when loans happened
df["application_date"] = pd.to_datetime(df["application_date"], errors="coerce")
df = df.dropna(subset=["application_date"])

# Fix loan amount and profit by removing dollar signs and commas
#  these need to be numbers so Python can do math with them
df["loan_amount"] = df["loan_amount"].str.replace("$", "", regex=False)
df["loan_amount"] = df["loan_amount"].str.replace(",", "", regex=False).astype(float)

df["profit"] = df["profit"].str.replace("$", "", regex=False)
df["profit"] = df["profit"].str.replace(",", "", regex=False)
df["profit"] = df["profit"].str.replace("-", "-", regex=False).astype(float)

# Fill in missing regions with Unknown
# he loan can still be used even if the region is missing
df["region"] = df["region"].fillna("Unknown")

# Fix industry names by removing spaces and making them consistent
# the same industry should not show up as different categories
df["industry"] = df["industry"].str.strip().str.title()

#  misspelled industry names
df["industry"] = df["industry"].replace(
    {"Resturants": "Restaurants", "Constrction": "Construction"}
)
# Fill missing credit scores with the median
# this keeps the loan records instead of deleting them
df["credit_score"] = df["credit_score"].fillna(df["credit_score"].median())

# Fix the employee count of 9999 because it is not realistic
# this looks like a placeholder instead of  real employee count
employee_median = df.loc[df["employees"] != 9999, "employees"].median()
df.loc[df["employees"] == 9999, "employees"] = employee_median

# Remove duplicate rows so loans are not counted twice
df = df.drop_duplicates()

print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────

# show when loans were submitted
df["application_month"] = df["application_date"].dt.month
# easy  to compare loans by year
df["application_year"] = df["application_date"].dt.year
# help group loans into parts of the year
df["application_quarter"] = df["application_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
# show basic statistics for the cleaned data
print("\nDescriptive stats (clean):")
print(df.describe())

#shows how many loans
#helps identify which region has the most loans
print("\nLoans by region:")
print(df.groupby("region")["loan_id"].count().sort_values(ascending=False))

# identify which industries borrow the most money
print("\nLoan amount by industry:")
print(df.groupby("industry")["loan_amount"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
#Q: which region uses the most loans

# count the number of loans in each region
loans_by_region = df.groupby("region")["loan_id"].count().sort_values(ascending=False)

print("\nBusiness Question 1: which region has the most loans")
print(loans_by_region)

# bar chart

import os
os.makedirs("charts", exist_ok=True)

plt.figure(figsize=(9, 5))
loans_by_region.plot(kind="bar")
plt.title("Number of Loans by Region")
plt.xlabel("Region")
plt.ylabel("Number of Loans")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/loans_by_region.png")
plt.show()

# find: tampa bay had the most loans with 1,395 applications




# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Q Which industry received the highest total loan amount

# ads up the loan amounts for each industry
loan_amount_by_industry = df.groupby("industry")["loan_amount"].sum().sort_values(ascending=False)

print("\nBusiness Question 2: Which industry received the highest total loan amount?")
print(loan_amount_by_industry)

# Create a bar chart
plt.figure(figsize=(10, 5))
loan_amount_by_industry.plot(kind="bar")
plt.title("Total Loan Amount by Industry")
plt.xlabel("Industry")
plt.ylabel("Total Loan Amount ($)")
import matplotlib.ticker as ticker

plt.gca().yaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"${x / 1_000_000:.0f}M")
)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/loan_amount_by_industry.png")
plt.show()

# find : retail received the highest total loan amount at $80,497,000

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Q: what is the most common loan status

# coumts the number of loans in each status
loans_by_status = df.groupby("loan_status")["loan_id"].count().sort_values(ascending=False)

print("\nBusiness Question 3: What is the most common loan status?")
print(loans_by_status)

# a bar chart
plt.figure(figsize=(8, 5))
loans_by_status.plot(kind="bar")
plt.title("Number of Loans by Status")
plt.xlabel("Loan Status")
plt.ylabel("Number of Loans")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("charts/loans_by_status.png")
plt.show()
 
# find: current was the most common loan status, with 3,268 loans

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")

#test git