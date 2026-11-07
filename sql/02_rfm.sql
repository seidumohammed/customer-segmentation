-- RFM (Recency, Frequency, Monetary) per customer.
-- Compatible with both SQLite and Postgres (uses julianday for SQLite;
-- swap the recency expression for `CURRENT_DATE - MAX(invoice_date)::date` on Postgres).

-- Step 1: clean transactions -- drop cancellations (invoice starts with 'C'),
-- missing customer IDs, and non-positive quantity/price rows.
DROP TABLE IF EXISTS clean_transactions;
CREATE TABLE clean_transactions AS
SELECT
    invoice,
    stock_code,
    description,
    quantity,
    invoice_date,
    unit_price,
    customer_id,
    country,
    quantity * unit_price AS line_total
FROM raw_transactions
WHERE customer_id IS NOT NULL
  AND customer_id != 'nan'
  AND customer_id != '<NA>'
  AND invoice NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0;

-- Step 2: RFM per customer, anchored to one day after the last transaction in the dataset.
DROP TABLE IF EXISTS customer_rfm;
CREATE TABLE customer_rfm AS
WITH snapshot AS (
    SELECT date(MAX(invoice_date), '+1 day') AS snapshot_date
    FROM clean_transactions
)
SELECT
    customer_id,
    CAST(julianday((SELECT snapshot_date FROM snapshot)) - julianday(MAX(invoice_date)) AS INTEGER) AS recency_days,
    COUNT(DISTINCT invoice) AS frequency,
    ROUND(SUM(line_total), 2) AS monetary,
    MIN(invoice_date) AS first_purchase,
    MAX(invoice_date) AS last_purchase
FROM clean_transactions
GROUP BY customer_id;
