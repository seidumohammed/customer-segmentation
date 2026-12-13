# Customer segmentation with RFM and KMeans

Groups the customers of a UK online retailer by how recently they ordered, how
often, and how much they spent, so that a marketing team can treat the groups
differently.

**Main result:** 19% of customers bring in 72% of sales. The full write-up is in
[reports/business_writeup.md](reports/business_writeup.md).

![Share of customers and share of sales for each segment](reports/figures/segment_shares.png)

| Segment | Customers | Share of customers | Share of sales | Average days since last order | Average orders | Average spend |
|---|---|---|---|---|---|---|
| Champions | 1,117 | 19.0% | 72.1% | 25 | 20.0 | £11,246 |
| At-Risk (was valuable) | 1,472 | 25.0% | 18.0% | 210 | 5.4 | £2,126 |
| Active / Mid-Value | 1,230 | 20.9% | 5.9% | 28 | 3.0 | £842 |
| Low-Value / Dormant | 2,059 | 35.0% | 4.0% | 393 | 1.4 | £342 |

5,878 customers and £17.43M of sales, December 2009 to December 2011.

## Data

[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), real
transactions from a UK online retailer. The file has 1,067,371 rows in two yearly
sheets. The first nine days of December 2010 are in both, so 22,523 rows are
repeated. The loader keeps them once, which leaves 1,044,848 rows. Joining the
sheets without this step would overstate sales to known customers by £0.31M.

## Method

1. **Load and clean in SQL.** Cancelled invoices, rows with no customer ID, and rows
   with no positive quantity or price are left out.
2. **Recency, frequency and monetary value (RFM)** are worked out per customer in SQL.
3. **KMeans.** The three measures are log-transformed and scaled, because a few very
   large buyers would otherwise form a group of their own.
4. **Number of groups.** Two groups have the best silhouette score (0.44), but only
   separate big spenders from everyone else. The model uses the best score from three
   groups upwards, which is four groups (0.37).
5. **Names.** Each group is named by how it compares with the median customer on the
   three measures, using a rule that covers all eight combinations.

![Customers by days since last order and number of orders](reports/figures/customer_map.png)

## Limits

- **It describes the past.** Nothing here shows how a group would respond to an offer.
  That needs a test with a control group.
- **Sales are counted before returns.** Cancelled invoices for these customers come to
  £1.09M. Taking them off leaves the Champions share at 72%, but single customers can
  be misplaced. Customer 12346 is a Champion with £77,556 of orders, nearly all of it
  one order that was cancelled.
- **23% of rows have no customer ID**, and 15% of sales. They are left out.
- **The groups have soft edges.** A silhouette of 0.37 is modest, so customers near a
  border could sit in either group. The groups themselves are stable: five other random
  starts gave almost the same result (adjusted Rand index of 0.996 or more).
- **Many customers are wholesalers**, according to the data source, so this is not a
  picture of ordinary shoppers.

These figures are in [reports/checks.csv](reports/checks.csv), written by `src/checks.py`.

## Run it

```bash
pip install -r requirements.txt
python src/load_data.py        # downloads the data and loads it
python src/run_sql.py          # cleans it and works out RFM
python src/segment.py          # groups the customers
python src/checks.py           # measures the limits above
python src/figures.py          # draws the charts
streamlit run src/dashboard.py # opens the dashboard
pytest
```

The pipeline uses a local SQLite file. Setting `DATABASE_URL` points it at PostgreSQL
instead (see `.env.example`). There is SQL for both, but only SQLite has been run from
end to end. The dashboard runs locally and is not hosted.

The 13 tests cover the naming rule, the choice of the number of groups, the repeated
days, and whether the published tables agree with each other. GitHub Actions runs them
on every push.

## Credit

Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5CG6D. Licensed under CC BY 4.0.
