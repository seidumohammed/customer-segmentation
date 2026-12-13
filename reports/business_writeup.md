# Customer segmentation: what it shows and what to try

**Data:** Online Retail II (UCI), a UK online retailer, December 2009 to December 2011.
**Customers:** 5,878 with an ID, who placed £17.43M of orders before cancellations.
**Method:** recency, frequency and monetary value per customer, grouped with KMeans.

## Main finding

**19% of customers (the Champions) bring in 72% of sales.** Keeping this small group
matters more to sales than any other group, and one campaign for everyone spends most of
its effort on customers who buy little.

| Segment | Customers | Share of customers | Share of sales | Average days since last order | Average orders | Average spend |
|---|---|---|---|---|---|---|
| **Champions** | 1,117 | 19.0% | 72.1% | 25 | 20.0 | £11,246 |
| **At-Risk (was valuable)** | 1,472 | 25.0% | 18.0% | 210 | 5.4 | £2,126 |
| **Active / Mid-Value** | 1,230 | 20.9% | 5.9% | 28 | 3.0 | £842 |
| **Low-Value / Dormant** | 2,059 | 35.0% | 4.0% | 393 | 1.4 | £342 |

## What each group looks like, and what to test

The data shows who bought what. It does not show costs, margins or replies to past
campaigns, so the actions below are ideas to test, not proven results.

**Champions (£12.6M of sales).** They order often and ordered about 25 days ago on
average. Losing 5% of their sales (£0.63M) would cost more than losing half of the
Dormant group's (£0.35M). *Test:* early access to new stock or a named contact, measured
by whether they keep ordering. A blanket discount is a risk here, because they already
buy without one.

**At-Risk, was valuable (£3.1M of sales).** They used to order, but not for about seven
months on average. *Test:* a win-back offer sent to a random half of the group, with the
other half as a control. For scale, 15% of this group's past sales is about £0.47M. That
is two years of sales, so a real campaign should expect less.

**Active / Mid-Value (£1.0M of sales).** They ordered recently and about as often as the
median customer, but spend slightly less. *Test:* bundles or volume prices that raise the
size of an order.

**Low-Value / Dormant (£0.7M of sales).** The largest group and the smallest share of
sales. The last order was 393 days ago on average. *Test:* only low-cost automated
messages.

## Suggested order of work

1. Run the win-back test on the At-Risk group first, with a control group.
2. Re-run the segmentation each month and list the customers who have moved from
   Champions to At-Risk.
3. Check after six months whether Active customers who got the offer became Champions more
   often than those who did not.

## Notes on the method

- RFM values are log-transformed before scaling. A few very large buyers otherwise pull a
  group of their own.
- Two groups give the best silhouette score (0.44) but only separate big spenders from
  everyone else. Four groups is the best score from three upwards (0.37). This trades a
  cleaner split for one a marketing team can act on. See `choose_k` in `src/segment.py`.
- Each group is named by whether its average meets the median customer on the three
  measures, with recency deciding between active and lapsing groups.
- The limits are listed in the [README](../README.md#limits).
