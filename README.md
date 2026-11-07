# Customer Segmentation: RFM + Clustering for Retention Strategy

End-to-end analytics project that segments retail customers by purchasing behavior, so a marketing team can target retention offers instead of blasting everyone the same campaign.

**Headline finding:** 19% of customers ("Champions") generate 72% of revenue. Full analysis in [reports/business_writeup.md](reports/business_writeup.md).

## Business problem
A retail company spends the same marketing budget on every customer. Segmentation identifies:
- **High-value loyal customers** → reward, don't discount
- **At-risk / lapsing customers** → win-back campaign
- **Growing / engaged customers** → upsell nurture
- **Low-value dormant customers** → deprioritize or low-cost automated touch

## Dataset
[Online Retail II (UCI)](https://archive.ics.uci.edu/dataset/502/online+retail+ii) — ~1M real transactions from a UK-based online retailer, 2009-2011 (amounts are in pounds sterling). Free, public, realistically messy (cancellations, missing customer IDs, returns) — mirrors real analyst work.

## Stack
- **SQL** (SQLite locally, Postgres in the cloud) — data cleaning, RFM calculation
- **Python** (pandas, scikit-learn) — KMeans clustering, validation
- **Cloud**: pipeline loads into a hosted Postgres (Neon/Supabase free tier) via `DATABASE_URL`, so it isn't "just a local CSV"
- **Dashboard**: Streamlit, deployed on Streamlit Community Cloud

## Setup
```
pip install -r requirements.txt
```
By default the pipeline runs against a local SQLite file (`data/processed/warehouse.db`) — zero infra needed. To run it against a real cloud Postgres instead, copy `.env.example` to `.env` and set `DATABASE_URL` to a Neon/Supabase connection string.

## Pipeline
1. `src/load_data.py` — downloads the dataset and loads raw transactions (SQLite or Postgres, via `src/db.py`)
2. `src/run_sql.py` — runs `sql/02_rfm.sql` (SQLite) or `sql/02_rfm_postgres.sql` (Postgres) to clean transactions and compute Recency/Frequency/Monetary per customer
3. `src/segment.py` — log-transforms RFM features, fits KMeans, labels segments, writes `data/processed/customer_segments.csv`
4. `reports/business_writeup.md` — segment profiles, recommended actions, estimated revenue impact
5. `src/dashboard.py` — Streamlit app for exploring segments (reads the CSV, no DB dependency at deploy time)

```
python src/load_data.py
python src/run_sql.py
python src/segment.py
streamlit run src/dashboard.py
```

## Status
- [x] Get dataset
- [x] Load + clean data (SQL)
- [x] RFM calculation (SQL)
- [x] Clustering (Python)
- [x] Business writeup
- [x] Dashboard (working locally)
- [ ] Cloud Postgres wired up and pipeline re-run against it
- [ ] Pushed to GitHub
- [ ] Deployed publicly on Streamlit Community Cloud
