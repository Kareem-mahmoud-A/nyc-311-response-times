"""
analysis.py - how fast does New York close a 311 complaint, and where does it lag?

The question
------------
311 is the front door of city government: noise, heat, parking, sanitation. The
service question a manager cares about is not how many requests arrive, but how long
people wait, which complaint types are slow, and whether the borough changes the wait.

Input:  data/requests_jan2025.csv   (one week of requests, 6-12 January 2025)
Output: outputs/by_complaint.csv    (volume and wait per complaint type)
        outputs/by_borough.csv      (volume and wait per borough)
        outputs/summary.md          (the numbers quoted in the README)
        outputs/*.png               (three charts)

Run:  python analysis.py
"""
import os

import matplotlib

matplotlib.use("Agg")  # we only save PNG files, so no screen is needed
import matplotlib.pyplot as plt
import pandas as pd

DATA = os.path.join("data", "requests_jan2025.csv")
OUT = "outputs"

# Complaints that are simply referrals, not work orders, would distort a "time to fix"
# comparison, so the analysis only keeps the ten most common types.
TOP_TYPES = 10


def load():
    frame = pd.read_csv(DATA, parse_dates=["created_date", "closed_date"])
    frame["resolution_days"] = (
        frame["closed_date"] - frame["created_date"]
    ).dt.total_seconds() / 86400
    return frame


def summarise(frame, column):
    grouped = (
        frame.groupby(column)
        .agg(
            requests=("unique_key", "count"),
            closed=("status", lambda s: (s == "Closed").sum()),
            median_days=("resolution_days", "median"),
            mean_days=("resolution_days", "mean"),
            ninetieth_days=("resolution_days", lambda s: s.quantile(0.9)),
        )
        .reset_index()
    )
    grouped["share_closed"] = grouped["closed"] / grouped["requests"]
    return grouped.sort_values("requests", ascending=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    frame = load()

    closed = frame[frame["resolution_days"].notna() & (frame["resolution_days"] >= 0)]
    top_types = frame["complaint_type"].value_counts().head(TOP_TYPES).index
    focus = closed[closed["complaint_type"].isin(top_types)]

    by_complaint = summarise(focus, "complaint_type")
    by_borough = summarise(focus, "borough").sort_values("median_days", ascending=False)

    by_complaint.to_csv(os.path.join(OUT, "by_complaint.csv"), index=False)
    by_borough.to_csv(os.path.join(OUT, "by_borough.csv"), index=False)

    overall_median = closed["resolution_days"].median()
    slowest = by_complaint.sort_values("median_days", ascending=False).iloc[0]
    fastest = by_complaint.sort_values("median_days").iloc[0]
    closed_share = (frame["status"] == "Closed").mean()

    summary = f"""# New York 311, one week in January 2025

Requests in the window: {len(frame):,}
Closed by the time the data was pulled: {closed_share:.1%}
Median time to close (closed requests): {overall_median:.2f} days

## Slowest and fastest of the ten most common complaint types

- Slowest: {slowest['complaint_type']} - median {slowest['median_days']:.1f} days,
  90% within {slowest['ninetieth_days']:.1f} days ({int(slowest['requests'])} requests)
- Fastest: {fastest['complaint_type']} - median {fastest['median_days']:.1f} days
  ({int(fastest['requests'])} requests)

## By borough

{by_borough[['borough', 'requests', 'median_days', 'ninetieth_days']].to_string(index=False)}
"""
    with open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8") as handle:
        handle.write(summary)
    print(summary)

    # Chart 1: median days by complaint type.
    ordered = by_complaint.sort_values("median_days")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(ordered["complaint_type"], ordered["median_days"], color="#0f766e")
    ax.set_title("Median days to close, ten most common complaint types")
    ax.set_xlabel("Days")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "median_days_by_type.png"), dpi=150)
    plt.close(fig)

    # Chart 2: the distribution of wait times for the most common type.
    most_common = by_complaint.iloc[0]["complaint_type"]
    sample = focus[focus["complaint_type"] == most_common]["resolution_days"].clip(upper=14)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.hist(sample, bins=29, color="#1f77b4")
    ax.set_title(f"Days to close: {most_common}")
    ax.set_xlabel("Days (capped at 14)")
    ax.set_ylabel("Requests")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "distribution_most_common.png"), dpi=150)
    plt.close(fig)

    # Chart 3: median days by borough.
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(by_borough["borough"], by_borough["median_days"], color="#0f766e")
    ax.set_title("Median days to close, by borough")
    ax.set_ylabel("Days")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "median_days_by_borough.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
