"""
Draw the two charts used in the README from the published segment file.

Usage:
    python src/figures.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "figures"

ORDER = ["Champions", "At-Risk (was valuable)", "Active / Mid-Value", "Low-Value / Dormant"]
COLOURS = dict(zip(ORDER, ["#2f6bd0", "#d97706", "#00a888", "#a3a9b3"]))
INK, DIM, GRID = "#12233d", "#55637a", "#e6e8ed"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"], "font.size": 13,
    "text.color": INK, "axes.labelcolor": DIM, "xtick.color": DIM, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
})


def shares(df: pd.DataFrame) -> None:
    """Share of customers beside share of sales, for each segment."""
    g = df.groupby("segment")["monetary"].agg(["count", "sum"]).loc[ORDER]
    customers, sales = g["count"] / g["count"].sum() * 100, g["sum"] / g["sum"].sum() * 100
    fig, ax = plt.subplots(figsize=(10, 6.25))
    y = np.arange(len(ORDER))[::-1]
    for offset, values, label, colour in [(0.19, customers, "Share of customers", "#a3a9b3"), (-0.19, sales, "Share of sales", "#2f6bd0")]:
        bars = ax.barh(y + offset, values, 0.34, color=colour, label=label)
        ax.bar_label(bars, [f"{v:.0f}%" for v in values], padding=5, color=INK, fontweight="semibold")
    ax.set_yticks(y, ORDER)
    ax.tick_params(length=0)
    ax.set_xlim(0, 82)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    ax.set_title(f"{customers.iloc[0]:.0f}% of customers bring in {sales.iloc[0]:.0f}% of sales", loc="left", fontsize=18, fontweight="bold", pad=16)
    fig.savefig(OUT / "segment_shares.png", dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def customer_map(df: pd.DataFrame) -> None:
    """Every customer by days since the last order and number of orders."""
    fig, ax = plt.subplots(figsize=(10, 6.25))
    rng = np.random.default_rng(0)
    for name in ORDER[::-1]:
        d = df[df["segment"] == name]
        # Orders are whole numbers, so a small shift keeps the dots from sitting on top of each other.
        ax.scatter(d["recency_days"] + 1, d["frequency"] * np.exp(rng.uniform(-0.09, 0.09, len(d))), s=13, alpha=0.6, lw=0, color=COLOURS[name], label=name)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([1, 7, 30, 90, 365], ["1", "7", "30", "90", "365"])
    ax.set_yticks([1, 3, 10, 30, 100, 300], ["1", "3", "10", "30", "100", "300"])
    ax.minorticks_off()
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.set_xlabel("Days since the last order, plus one (log scale)")
    ax.set_ylabel("Number of orders (log scale)")
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="upper right", frameon=False, markerscale=2.6)
    ax.set_title(f"{len(df):,} customers in four groups", loc="left", fontsize=18, fontweight="bold", pad=16)
    fig.savefig(OUT / "customer_map.png", dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ROOT / "data" / "processed" / "customer_segments.csv")
    shares(df)
    customer_map(df)
    print("Wrote reports/figures/segment_shares.png and customer_map.png")


if __name__ == "__main__":
    main()
