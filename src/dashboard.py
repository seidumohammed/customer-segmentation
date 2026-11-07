"""
Streamlit dashboard for exploring customer segments.

Reads data/processed/customer_segments.csv (produced by src/segment.py) so it
has no database dependency at deploy time -- makes it trivial to host on
Streamlit Community Cloud.

Usage:
    streamlit run src/dashboard.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "processed" / "customer_segments.csv"

SEGMENT_ORDER = ["Champions", "At-Risk (was valuable)", "Loyal / High-Value", "Low-Value / Dormant"]
SEGMENT_COLORS = {
    "Champions": "#2ca02c",
    "At-Risk (was valuable)": "#d62728",
    "Loyal / High-Value": "#1f77b4",
    "Low-Value / Dormant": "#7f7f7f",
}

st.set_page_config(page_title="Customer Segmentation", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["segment"] = pd.Categorical(df["segment"], categories=SEGMENT_ORDER, ordered=True)
    return df


df = load_data()

st.title("Customer Segmentation Dashboard")
st.caption("RFM + KMeans segmentation on the Online Retail II dataset (5,878 customers, $17.7M lifetime revenue)")

segments = st.multiselect("Filter by segment", SEGMENT_ORDER, default=SEGMENT_ORDER)
filtered = df[df["segment"].isin(segments)]

col1, col2, col3 = st.columns(3)
col1.metric("Customers shown", f"{len(filtered):,}")
col2.metric("Total revenue", f"${filtered['monetary'].sum():,.0f}")
col3.metric("Avg orders / customer", f"{filtered['frequency'].mean():.1f}")

st.subheader("Revenue concentration by segment")
summary = (
    filtered.groupby("segment", observed=True)
    .agg(customers=("customer_id", "count"), total_revenue=("monetary", "sum"))
    .reset_index()
)
summary["pct_revenue"] = (summary["total_revenue"] / summary["total_revenue"].sum() * 100).round(1)
summary["pct_customers"] = (summary["customers"] / summary["customers"].sum() * 100).round(1)

bar = (
    alt.Chart(summary)
    .mark_bar()
    .encode(
        x=alt.X("segment:N", sort=SEGMENT_ORDER, title="Segment"),
        y=alt.Y("total_revenue:Q", title="Total revenue ($)"),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(SEGMENT_COLORS.keys()), range=list(SEGMENT_COLORS.values())), legend=None),
        tooltip=["segment", "customers", "total_revenue", "pct_customers", "pct_revenue"],
    )
    .properties(height=350)
)
st.altair_chart(bar, use_container_width=True)

st.dataframe(
    summary.rename(columns={
        "segment": "Segment", "customers": "Customers", "total_revenue": "Total Revenue",
        "pct_customers": "% of Customers", "pct_revenue": "% of Revenue",
    }),
    use_container_width=True,
    hide_index=True,
)

st.subheader("Recency vs. Frequency vs. Monetary by segment")
scatter = (
    alt.Chart(filtered)
    .mark_circle(size=40, opacity=0.5)
    .encode(
        x=alt.X("recency_days:Q", title="Recency (days since last order)"),
        y=alt.Y("frequency:Q", title="Frequency (orders)"),
        size=alt.Size("monetary:Q", title="Lifetime spend ($)"),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(SEGMENT_COLORS.keys()), range=list(SEGMENT_COLORS.values()))),
        tooltip=["customer_id", "recency_days", "frequency", "monetary", "segment"],
    )
    .properties(height=450)
    .interactive()
)
st.altair_chart(scatter, use_container_width=True)

st.subheader("Look up a customer")
customer_id = st.text_input("Customer ID")
if customer_id:
    match = df[df["customer_id"].astype(str) == customer_id.strip()]
    if match.empty:
        st.warning("No customer with that ID.")
    else:
        st.dataframe(match, use_container_width=True, hide_index=True)

with st.expander("Segment definitions"):
    st.markdown(
        """
- **Champions** — recent, frequent, high spend. Protect and reward; don't discount.
- **At-Risk (was valuable)** — used to spend well, haven't ordered in ~7 months on average. Highest-ROI win-back target.
- **Loyal / High-Value** — recently active, average order frequency, not yet high spend. Upsell/cross-sell candidates.
- **Low-Value / Dormant** — largest group by headcount, smallest by revenue. Automated low-cost touch only.

See `reports/business_writeup.md` for the full analysis.
        """
    )
