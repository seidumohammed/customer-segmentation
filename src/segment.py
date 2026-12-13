"""
Cluster customers into segments using KMeans on their RFM features.

Reads customer_rfm from the warehouse, scales Recency/Frequency/Monetary,
picks k via silhouette score, fits KMeans, and writes a labeled
customer_segments table plus a CSV for the dashboard.

Usage:
    python src/segment.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from db import get_engine

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"
PROCESSED_DIR = ROOT / "data" / "processed"

K_RANGE = range(2, 8)
RANDOM_STATE = 42


def choose_k(X_scaled: np.ndarray) -> tuple[int, pd.DataFrame]:
    scores = []
    for k in K_RANGE:
        model = KMeans(n_clusters=k, random_state=RANDOM_STATE, n_init=10)
        labels = model.fit_predict(X_scaled)
        score = silhouette_score(X_scaled, labels)
        scores.append({"k": k, "inertia": model.inertia_, "silhouette": score})
    scores_df = pd.DataFrame(scores)

    # The pure argmax silhouette on RFM data is almost always k=2 (just
    # "spenders" vs "everyone else") because that split is geometrically
    # cleanest -- but it's not actionable for a marketing team. We instead
    # take the k>=3 with the highest silhouette score, trading a little
    # statistical purity for a segmentation granular enough to drive
    # different campaigns. See reports/business_writeup.md.
    candidates = scores_df[scores_df["k"] >= 3].reset_index(drop=True)
    best_k = int(candidates.loc[candidates["silhouette"].idxmax(), "k"])
    return best_k, scores_df


def label_segment(row: pd.Series, medians: pd.Series) -> str:
    """Label a cluster center by how many of the 3 RFM dimensions beat the
    overall median ("engagement score" 0-3), using recency to break ties
    between still-engaged and lapsing customers. Covers all 8 combinations
    explicitly -- an earlier if/elif chain had an uncovered case (recent +
    average frequency + below-median spend) that silently fell through to
    "Low-Value / Dormant", mislabeling an actually-engaged group.

    "Active / Mid-Value" means recent plus one of the other two. It is not
    called high value, because in this data the group spends slightly less than
    the median customer."""
    recent = row["recency_days"] <= medians["recency_days"]
    frequent = row["frequency"] >= medians["frequency"]
    high_value = row["monetary"] >= medians["monetary"]
    score = sum([recent, frequent, high_value])

    if score == 3:
        return "Champions"
    if score == 2:
        return "Active / Mid-Value" if recent else "At-Risk (was valuable)"
    if score == 1:
        return "New / Onboarding" if recent else "At-Risk (was valuable)"
    return "Low-Value / Dormant"


def main() -> None:
    engine = get_engine(PROCESSED_DIR / "warehouse.db")
    rfm = pd.read_sql("SELECT * FROM customer_rfm", engine)

    # RFM features are heavily right-skewed (a few whale customers dominate
    # Monetary/Frequency). Without a log transform, KMeans just isolates those
    # outliers as their own tiny cluster instead of finding useful segments.
    features = rfm[["recency_days", "frequency", "monetary"]].apply(np.log1p)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(features)

    best_k, scores_df = choose_k(X_scaled)
    print("k evaluation:\n", scores_df)
    print(f"Selected k={best_k} by silhouette score")

    model = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=10)
    rfm["cluster"] = model.fit_predict(X_scaled)

    medians = rfm[["recency_days", "frequency", "monetary"]].median()
    cluster_centers = rfm.groupby("cluster")[["recency_days", "frequency", "monetary"]].mean()
    rfm["segment"] = rfm["cluster"].map(
        lambda c: label_segment(cluster_centers.loc[c], medians)
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    scores_df.to_csv(REPORTS_DIR / "k_selection_scores.csv", index=False)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    rfm.to_csv(PROCESSED_DIR / "customer_segments.csv", index=False)
    rfm.to_sql("customer_segments", engine, if_exists="replace", index=False)

    summary = (
        rfm.groupby("segment")
        .agg(customers=("customer_id", "count"),
             avg_recency=("recency_days", "mean"),
             avg_frequency=("frequency", "mean"),
             avg_monetary=("monetary", "mean"),
             total_monetary=("monetary", "sum"))
        .sort_values("total_monetary", ascending=False)
        .round(1)
    )
    print("\nSegment summary:\n", summary)
    summary.to_csv(REPORTS_DIR / "segment_summary.csv")

    print(f"\nWrote data/processed/customer_segments.csv and reports/segment_summary.csv")


if __name__ == "__main__":
    main()
