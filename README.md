# Customer Segmentation: RFM + Clustering for Retention Strategy

End-to-end analytics project that segments retail customers by purchasing behavior, so a marketing team can target retention offers instead of blasting everyone the same campaign.

## Business problem
A retail company spends the same marketing budget on every customer. Segmentation identifies:
- **High-value loyal customers** → reward, don't discount
- **At-risk / lapsing customers** → win-back campaign
- **New customers** → onboarding nurture
- **Low-value one-time buyers** → deprioritize or low-cost automated touch

## Dataset
[Online Retail II (UCI)](https://archive.ics.uci.edu/dataset/502/online+retail+ii) — ~1M real transactions from a UK-based online retailer, 2009-2011. Free, public, realistically messy (cancellations, missing customer IDs, returns) — mirrors real analyst work.

## Stack
- **SQL** (Postgres, run locally via Docker or on a free-tier cloud instance) — data cleaning, RFM calculation
- **Python** (pandas, scikit-learn) — KMeans clustering, validation, visualization
- **Cloud**: load into a hosted Postgres (Supabase/Neon free tier) or BigQuery, so the pipeline isn't "just a local CSV"
- **Dashboard**: Streamlit or Looker Studio for the business-facing view

## Pipeline
1. `sql/01_schema.sql` — raw table schema
2. `src/load_data.py` — download/clean raw data, load to Postgres
3. `sql/02_rfm.sql` — compute Recency, Frequency, Monetary per customer
4. `src/segment.py` — KMeans clustering on RFM features, label segments
5. `notebooks/eda_and_validation.ipynb` — exploratory analysis, cluster validation (silhouette score, elbow method)
6. `reports/business_writeup.md` — segment profiles, recommended actions, estimated revenue impact
7. `src/dashboard.py` — Streamlit app for exploring segments

## Status
- [ ] Get dataset
- [ ] Set up Postgres (local or cloud)
- [ ] Load + clean data (SQL)
- [ ] RFM calculation (SQL)
- [ ] Clustering (Python)
- [ ] Business writeup
- [ ] Dashboard
- [ ] Deploy dashboard publicly + polish README with screenshots
