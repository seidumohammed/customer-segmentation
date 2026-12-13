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

SEGMENT_ORDER = ["Champions", "At-Risk (was valuable)", "Active / Mid-Value", "Low-Value / Dormant"]
SEGMENT_COLORS = {
    "Champions": "#2f6bd0",
    "At-Risk (was valuable)": "#d97706",
    "Active / Mid-Value": "#00a888",
    "Low-Value / Dormant": "#a3a9b3",
}

st.set_page_config(page_title="Customer Segmentation", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df["segment"] = pd.Categorical(df["segment"], categories=SEGMENT_ORDER, ordered=True)
    return df


df = load_data()

st.title("Customer Segmentation Dashboard")
st.caption(
    f"RFM and KMeans on the Online Retail II dataset: {len(df):,} customers and £{df['monetary'].sum() / 1e6:.1f}M of sales, "
    "December 2009 to December 2011, before cancelled orders are taken off"
)

segments = st.multiselect("Filter by segment", SEGMENT_ORDER, default=SEGMENT_ORDER)
filtered = df[df["segment"].isin(segments)]

col1, col2, col3 = st.columns(3)
col1.metric("Customers shown", f"{len(filtered):,}")
col2.metric("Total sales", f"£{filtered['monetary'].sum():,.0f}")
col3.metric("Avg orders / customer", f"{filtered['frequency'].mean():.1f}")

st.subheader("Sales by segment")
summary = (
    filtered.groupby("segment", observed=True)
    .agg(customers=("customer_id", "count"), total_revenue=("monetary", "sum"))
    .reset_index()
)
summary["pct_revenue"] = (summary["total_revenue"] / summary["total_revenue"].sum() * 100).round(1)
summary["pct_customers"] = (summary["customers"] / summary["customers"].sum() * 100).round(1)
summary["total_revenue"] = summary["total_revenue"].round(0)

bar = (
    alt.Chart(summary)
    .mark_bar()
    .encode(
        y=alt.Y("segment:N", sort=SEGMENT_ORDER, title=None, axis=alt.Axis(labelLimit=200)),
        x=alt.X("total_revenue:Q", title="Total sales (£)"),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(SEGMENT_COLORS.keys()), range=list(SEGMENT_COLORS.values())), legend=None),
        tooltip=["segment", "customers", "total_revenue", "pct_customers", "pct_revenue"],
    )
    .properties(height=240)
)
st.altair_chart(bar, width="stretch")

st.dataframe(
    summary.rename(columns={
        "segment": "Segment", "customers": "Customers", "total_revenue": "Sales (£)",
        "pct_customers": "% of customers", "pct_revenue": "% of sales",
    }),
    width="stretch",
    hide_index=True,
)

st.subheader("How recently and how often each customer ordered")
scatter = (
    alt.Chart(filtered)
    .mark_circle(size=40, opacity=0.5)
    .encode(
        x=alt.X("recency_days:Q", title="Days since the last order (log scale)", scale=alt.Scale(type="symlog")),
        y=alt.Y("frequency:Q", title="Number of orders (log scale)", scale=alt.Scale(type="log")),
        size=alt.Size("monetary:Q", title="Lifetime spend (£)"),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(SEGMENT_COLORS.keys()), range=list(SEGMENT_COLORS.values()))),
        tooltip=["customer_id", "recency_days", "frequency", "monetary", "segment"],
    )
    .properties(height=450)
)
st.altair_chart(scatter, width="stretch")

st.subheader("Look up a customer")
customer_id = st.text_input("Customer ID")
if customer_id:
    match = df[df["customer_id"].astype(str) == customer_id.strip()]
    if match.empty:
        st.warning("No customer with that ID.")
    else:
        st.dataframe(match, width="stretch", hide_index=True)

with st.expander("Segment definitions"):
    st.markdown(
        """
- **Champions**: recent, frequent, high spend. The group to keep.
- **At-Risk (was valuable)**: spent well, but have not ordered for about 7 months on average. The group to test a win-back offer on.
- **Active / Mid-Value**: ordered recently, with a typical number of orders and slightly below typical spend.
- **Low-Value / Dormant**: the largest group by number of customers and the smallest by revenue.

See `reports/business_writeup.md` for the full analysis.
        """
    )
