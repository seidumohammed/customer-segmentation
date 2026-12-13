"""
Measure what the segmentation leaves out and how stable it is.

Writes reports/checks.csv, the source of the limits quoted in the README.

Usage:
    python src/checks.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler

from db import get_engine

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    engine = get_engine(ROOT / "data" / "processed" / "warehouse.db")
    raw = pd.read_sql("SELECT invoice, quantity, unit_price, customer_id FROM raw_transactions", engine)
    segments = pd.read_csv(ROOT / "data" / "processed" / "customer_segments.csv", dtype={"customer_id": str})

    value = raw["quantity"] * raw["unit_price"]
    known = ~raw["customer_id"].isin(["<NA>", "nan"])
    cancelled = raw["invoice"].astype(str).str.startswith("C")
    sale = ~cancelled & (raw["quantity"] > 0) & (raw["unit_price"] > 0)

    returns = value[cancelled & known].groupby(raw["customer_id"]).sum()
    net = segments["monetary"] + segments["customer_id"].map(returns).fillna(0)
    champions = segments["segment"] == "Champions"

    X = StandardScaler().fit_transform(segments[["recency_days", "frequency", "monetary"]].apply(np.log1p))
    k = segments["cluster"].nunique()
    agreement = [adjusted_rand_score(segments["cluster"], KMeans(k, random_state=seed, n_init=10).fit_predict(X)) for seed in range(5)]

    checks = {
        "rows_after_removing_overlap": len(raw),
        "rows_without_customer_id_pct": (~known).mean() * 100,
        "sales_without_customer_id_pct": value[sale & ~known].sum() / value[sale].sum() * 100,
        "sales_with_customer_id_gbp": value[sale & known].sum(),
        "cancelled_with_customer_id_gbp": -value[cancelled & known].sum(),
        "champions_share_of_customers_pct": champions.mean() * 100,
        "champions_share_of_sales_pct": segments["monetary"][champions].sum() / segments["monetary"].sum() * 100,
        "champions_share_net_of_cancelled_pct": net[champions].sum() / net.sum() * 100,
        "lowest_agreement_across_five_other_seeds_ari": min(agreement),
    }
    out = pd.Series(checks, name="value").rename_axis("check").reset_index()
    out["value"] = out["value"].round(3)
    out.to_csv(ROOT / "reports" / "checks.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
