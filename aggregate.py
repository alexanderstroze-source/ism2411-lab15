"""ISM2411 Lab 15 – 2025 retail sales."""
import calendar
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parent
charts = root / "charts"
charts.mkdir(exist_ok=True)
df = pd.read_csv(root / "data/clean_sales.csv", parse_dates=["order_date"])
sns.set_theme(style="whitegrid", context="notebook")
teal, blue = "#08756c", "#486785"
dollars = StrMethodFormatter("${x:,.0f}")


def save(fig, filename):
    fig.tight_layout()
    fig.savefig(charts / filename, dpi=150, bbox_inches="tight")
    plt.close(fig)


# Q1. Which region generated the most revenue in 2025?
regional = (df.groupby("region")["revenue"].sum().reset_index()
            .sort_values("revenue", ascending=False))
fig, ax = plt.subplots(figsize=(8, 4.8))
bars = ax.bar(regional.region, regional.revenue, color=[teal, blue, blue, blue])
ax.bar_label(bars, labels=[f"${v:,.0f}" for v in regional.revenue], padding=4)
ax.margins(y=0.15)
ax.set(title="The South led regional revenue in 2025", xlabel="Region",
       ylabel="Total revenue ($)")
ax.yaxis.set_major_formatter(dollars)
ax.set_axisbelow(True)
ax.grid(axis="x", visible=False)
fig.text(0.12, -0.02, "108 orders with no recorded region are excluded from this chart.")
save(fig, "q1_revenue_by_region.png")
# The South generated $575,322.98, the highest total among the four named regions.

# Q2. When did monthly revenue peak, and how far above average was it?
df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)
avg = monthly.mean()
peak = monthly.idxmax()
fig, ax = plt.subplots(figsize=(9, 4.8))
ax.plot(monthly.index, monthly, marker="o", color=teal, linewidth=2.5)
ax.axhline(avg, linestyle="--", color=blue, label=f"Monthly average  ${avg:,.2f}")
ax.legend(loc="upper left")
ax.set_xticks(monthly.index, [calendar.month_abbr[i] for i in monthly.index])
ax.set(title="Revenue peaked in December after an autumn rebound",
       xlabel="Month of 2025", ylabel="Monthly revenue ($)")
ax.yaxis.set_major_formatter(dollars)
save(fig, "q2_monthly_trend.png")
print(f"{calendar.month_name[peak]} peaked at ${monthly.max():,.2f}, "
      f"{100 * (monthly.max() / avg - 1):.1f}% above the monthly average.")

# Q3. What revenue is typical for an order?
# Exercise 5: With Seaborn, data=df and x="revenue" select the column by name.
fig, ax = plt.subplots(figsize=(9, 4.8))
sns.histplot(data=df, x="revenue", bins=20, color=teal, ax=ax)
median, mean = df.revenue.median(), df.revenue.mean()
ax.axvline(median, color="#202e40", label=f"Median  ${median:,.2f}")
ax.axvline(mean, color="#a6441e", linestyle="--", label=f"Mean  ${mean:,.2f}")
ax.legend()
ax.set(title="A few large orders pull the average above the median",
       xlabel="Revenue per order ($)", ylabel="Number of orders")
ax.xaxis.set_major_formatter(dollars)
save(fig, "q3_order_distribution.png")
print(f"Median order: ${median:,.2f}. Mean order: ${mean:,.2f}.")
# The long right tail pulls up the mean, so the median better represents a typical order.

# Q4. Which product categories bring in the most revenue per order?
# Horizontal bars share a zero baseline and give the category names room to fit.
category = df.groupby("product_category")["revenue"].mean().sort_values()
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(category.index, category, color=[blue] * (len(category) - 1) + [teal])
ax.bar_label(bars, labels=[f"${v:,.2f}" for v in category], padding=4)
ax.margins(x=0.16)
ax.set(title="Electronics brings in the most revenue per order",
       xlabel="Average revenue per order ($)", ylabel="Product category")
ax.xaxis.set_major_formatter(dollars)
save(fig, "q4_custom.png")

# Exercise 6. Do order volume and average order value have the same leader?
summary = df.groupby("region", dropna=False).agg(
    total_revenue=("revenue", "sum"), order_count=("order_id", "count"))
summary.index = summary.index.fillna("Unassigned")
summary["average_order_value"] = summary.total_revenue / summary.order_count
print(summary.round(2).to_string())
# South has the most orders (1,457). North has the highest average value ($423.03).

# Self-assessment 1. The ranked bars allow identification of the regional and category leaders easily.
# to spot. The December figure has a line drawn as an average for the month. The mean and
#The reason a typical order is smaller than the average is explained by the median markers.
# Self-assessment 2. South earned $575,322.98, 29.0% above the four-region average.
# December earned $198,798.23, 31.2% above the $151,510.77 monthly average.
# Across 4,674 orders, the median was about $143 and the mean was $388.99.
# Self-assessment 3. Deciding what to do with the 108 missing areas was a tricky choice.
# category in the overall totals is the same as putting "Unassigned" in the
#This would create a false norm for measuring against actual regions, which is the fifth region.
