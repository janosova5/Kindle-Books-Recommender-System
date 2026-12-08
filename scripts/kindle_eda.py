"""
EDA for the Problem Definition Report - Amazon Reviews'23, Kindle_Store 5-core
Run in a notebook:  %run kindle_eda.py   (STEP 2, after kindle_download.py)
Prints all numbers for the report and saves 2 figures.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PATH = "Kindle_Store.csv" if os.path.exists("Kindle_Store.csv") else "Kindle_Store.csv.gz"

# --- loading: IDs as category save memory (strings would take several GB) ---
df = pd.read_csv(PATH, dtype={"user_id": "category", "parent_asin": "category",
                              "rating": "float32", "timestamp": "int64"})

print("=== 2. SIZE ===")
print(f"File size: {os.path.getsize(PATH)/1e6:.0f} MB")
print(f"Memory in pandas: {df.memory_usage(deep=True).sum()/1e6:.0f} MB")
n, U, I = len(df), df.user_id.nunique(), df.parent_asin.nunique()
print(f"Rows (interactions): {n:,}  Users: {U:,}  Books: {I:,}")
print(f"Density of the user x item matrix: {n/(U*I):.2e}  (sparsity {100*(1-n/(U*I)):.4f} %)")

print("\n=== 5. MISSING VALUES ===")
print(df.isna().sum())

print("\n=== 6. QUALITY ===")
print("Duplicate rows:", df.duplicated().sum())
print("Duplicate user-item pairs:", df.duplicated(["user_id", "parent_asin"]).sum())
print("Ratings outside 1-5:", (~df.rating.isin([1, 2, 3, 4, 5])).sum())
ts = pd.to_datetime(df.timestamp, unit="ms")
print("Time range:", ts.min(), "->", ts.max())
print("Ratings before 2007 (before the Kindle launch):", (ts < "2007-11-19").sum())
burst = df.groupby(["user_id", "timestamp"], observed=True).size()
print("User-timestamp pairs with >1 review in the same millisecond:", (burst > 1).sum())

print("\n=== 4./8. TARGET: RATING DISTRIBUTION ===")
print(df.rating.value_counts(normalize=True).sort_index().round(3))

print("\n=== 3./7. STRUCTURE: USER ACTIVITY AND BOOK POPULARITY ===")
upc = df.user_id.value_counts()
ipc = df.parent_asin.value_counts()
pct = [.5, .9, .99]
print("Interactions per user:\n", upc.describe(percentiles=pct).round(1))
print("Interactions per book:\n", ipc.describe(percentiles=pct).round(1))
print(f"Share of interactions on the top 1 % of books: {ipc.iloc[:max(1, I//100)].sum()/n:.1%}")
print("Most active user:", upc.index[0], upc.iloc[0], "ratings")

print("\n=== 7. DRIFT OVER TIME ===")
yearly = df.groupby(ts.dt.year)["rating"].agg(["size", "mean"]).round(3)
print(yearly)

# --- Figure 1: rating distribution + number of ratings and mean rating over time ---
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
df.rating.value_counts().sort_index().plot.bar(ax=ax[0], color="steelblue")
ax[0].set(title="Rating distribution", xlabel="rating", ylabel="count")
ax[1].bar(yearly.index, yearly["size"], color="lightgray")
ax[1].set(title="Ratings over time", xlabel="year", ylabel="number of ratings")
ax2 = ax[1].twinx()
ax2.plot(yearly.index, yearly["mean"], color="darkred", marker="o", ms=3)
ax2.set_ylabel("mean rating", color="darkred")
plt.tight_layout(); plt.savefig("fig1_ratings_time.png", dpi=150)

# --- Figure 2: long tail (log-log) ---
fig, ax = plt.subplots(figsize=(5.5, 3.8))
for s, lab in [(upc, "users"), (ipc, "books")]:
    vc = s.value_counts().sort_index()
    ax.loglog(vc.index, vc.values, ".", ms=3, label=lab)
ax.set(title="Number of interactions per entity (log-log)",
       xlabel="number of interactions", ylabel="number of entities")
ax.legend(); plt.tight_layout(); plt.savefig("fig2_long_tail.png", dpi=150)
print("\nSaved: fig1_ratings_time.png, fig2_long_tail.png")
