-- Raw transactions table, mirrors the Online Retail II columns as-is (no cleaning yet).
CREATE TABLE IF NOT EXISTS raw_transactions (
    invoice         TEXT,
    stock_code      TEXT,
    description     TEXT,
    quantity        INTEGER,
    invoice_date    TIMESTAMP,
    unit_price      NUMERIC(10, 2),
    customer_id     TEXT,
    country         TEXT
);

CREATE INDEX IF NOT EXISTS idx_raw_transactions_customer_id ON raw_transactions (customer_id);
CREATE INDEX IF NOT EXISTS idx_raw_transactions_invoice_date ON raw_transactions (invoice_date);
