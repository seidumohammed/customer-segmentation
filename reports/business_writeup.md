# Customer Segmentation — Business Writeup

**Dataset:** Online Retail II (UCI) — 1,067,371 line items, Dec 2009–Dec 2011, UK-based online retailer.
**Method:** RFM (Recency, Frequency, Monetary) per customer, computed in SQL from cleaned transactions (cancellations and missing customer IDs excluded), then KMeans clustering (k=4) on log-transformed, standardized RFM features.
**Population:** 5,878 customers, £17.74M in total historical revenue.

## Headline finding

**19% of customers (Champions) generate 72% of revenue.** This is a textbook Pareto pattern — it means the single highest-leverage move isn't acquiring new customers, it's protecting and growing this small group, and it means a "one-size-fits-all" email campaign is wasting most of its effort on customers who will never be equally valuable.

## Segment profiles

| Segment | Customers | % of customers | % of revenue | Avg recency (days) | Avg orders | Avg lifetime spend |
|---|---|---|---|---|---|---|
| **Champions** | 1,117 | 19.0% | 72.2% | 25 | 20.0 | £11,466 |
| **At-Risk (was valuable)** | 1,478 | 25.1% | 17.9% | 211 | 5.4 | £2,148 |
| **Loyal / High-Value** | 1,228 | 20.9% | 5.9% | 28 | 3.0 | £855 |
| **Low-Value / Dormant** | 2,055 | 35.0% | 4.0% | 393 | 1.4 | £346 |

*("Loyal / High-Value" here means recently active with average order frequency but below-median spend — i.e., engaged customers still growing into higher value, not yet big spenders.)*

## What each segment means and what to do about it

**Champions (1,117 customers, £12.8M lifetime revenue)**
Buy often (20 orders on average), spend heavily, and purchased recently (25 days ago on average). These customers are not price-sensitive discount targets — a blanket discount here is money left on the table.
- *Action:* white-glove retention — early access to new stock, a loyalty tier, dedicated account contact for the top decile. Losing even 5% of this group to a competitor is a bigger revenue hit than losing 50% of the Dormant segment.

**At-Risk / was valuable (1,478 customers, £3.2M lifetime revenue)**
Used to order frequently and spend well (5.4 orders, £2,148 lifetime) but haven't purchased in ~7 months on average. This is the segment with the single largest recoverable upside.
- *Action:* time-boxed win-back campaign — personalized "we miss you" offer referencing their past purchase category, with urgency (e.g., 14-day window). Even a 15% reactivation rate here is worth roughly £475K in reactivated lifetime value.

**Loyal / High-Value — recent, engaged, growing (1,228 customers, £1.0M lifetime revenue)**
Recently active, ordering at an average cadence, but haven't yet crossed into high-spend territory. This is the group most likely to convert into tomorrow's Champions with the right nudge.
- *Action:* upsell/cross-sell nurture — bundle offers, "customers like you also bought," volume-discount tiers to increase order size and frequency.

**Low-Value / Dormant (2,055 customers, £0.7M lifetime revenue)**
Largest group by headcount (35%) but smallest revenue contribution (4%). Recency averages 393 days — effectively churned.
- *Action:* low-cost automated touch only (generic newsletter, seasonal promo). Do not spend sales/CS time here — the math doesn't support it. A small, cheap reactivation email is worth testing, but this segment should not compete for budget against At-Risk or Champions initiatives.

## Suggested next steps for the business

1. Launch the At-Risk win-back campaign first — it has the clearest, highest-ROI action and a defined success metric (reactivation rate × recovered lifetime value).
2. Set up an automated monthly re-run of this segmentation (the pipeline already supports this) so customers moving between segments (e.g., Champion → At-Risk) trigger an alert before they fully churn.
3. Track whether "Loyal / High-Value" customers who receive the upsell nurture graduate into Champions within 2 quarters — this validates whether the segmentation is actually driving behavior change, not just describing it.

## Methodology notes (for technical reviewers)

- RFM features are log-transformed before scaling — Monetary and Frequency are heavily right-skewed by a small number of whale customers, and without the transform, KMeans just isolates those outliers into their own tiny cluster (silhouette-optimal at k=2, but not business-actionable).
- k was chosen as the smallest local peak in silhouette score at k≥3 (k=4, silhouette 0.365) rather than the global argmax (k=2, silhouette 0.440) — the 2-cluster solution is statistically "cleaner" but only separates "spenders" from "everyone else," which doesn't support differentiated campaigns. This is a documented, deliberate trade of statistical purity for business granularity, not an error. See `src/segment.py::choose_k`.
- Segment labels are assigned from an explicit engagement score (count of RFM dimensions above the population median, tie-broken by recency) rather than an ad hoc rule chain, to guarantee every cluster gets an unambiguous label.
