-- Postgres version of 02_rfm.sql (date arithmetic differs from SQLite).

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

DROP TABLE IF EXISTS customer_rfm;
CREATE TABLE customer_rfm AS
WITH snapshot AS (
    SELECT (MAX(invoice_date)::date + INTERVAL '1 day') AS snapshot_date
    FROM clean_transactions
)
SELECT
    customer_id,
    EXTRACT(DAY FROM ((SELECT snapshot_date FROM snapshot) - MAX(invoice_date)))::INTEGER AS recency_days,
    COUNT(DISTINCT invoice) AS frequency,
    ROUND(SUM(line_total)::numeric, 2) AS monetary,
    MIN(invoice_date) AS first_purchase,
    MAX(invoice_date) AS last_purchase
FROM clean_transactions
GROUP BY customer_id;
