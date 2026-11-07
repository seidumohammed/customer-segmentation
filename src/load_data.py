"""
Download the Online Retail II dataset (UCI) and load raw transactions into a database.

By default writes to a local SQLite file at data/processed/warehouse.db so the
pipeline runs with zero infra. Set DATABASE_URL (e.g. a Supabase/Neon Postgres
connection string) to load into a real cloud Postgres instance instead -- that's
the version to point at from the deployed dashboard.

Usage:
    python src/load_data.py
    DATABASE_URL=postgresql://user:pass@host:5432/db python src/load_data.py
"""

import io
import os
import zipfile
from pathlib import Path

import pandas as pd
import requests
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
DATASET_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"

COLUMN_RENAME = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "unit_price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def download_dataset() -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_path = RAW_DIR / "online_retail_II.xlsx"
    if xlsx_path.exists():
        print(f"Found cached dataset at {xlsx_path}")
        return xlsx_path

    print(f"Downloading dataset from {DATASET_URL} ...")
    resp = requests.get(DATASET_URL, timeout=120)
    resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        xlsx_name = next(n for n in zf.namelist() if n.endswith(".xlsx"))
        with zf.open(xlsx_name) as src, open(xlsx_path, "wb") as dst:
            dst.write(src.read())

    print(f"Saved dataset to {xlsx_path}")
    return xlsx_path


def load_transactions(xlsx_path: Path) -> pd.DataFrame:
    print("Reading both sheets (2009-2010 and 2010-2011) ...")
    sheets = pd.read_excel(xlsx_path, sheet_name=None)
    df = pd.concat(sheets.values(), ignore_index=True)
    df = df.rename(columns=COLUMN_RENAME)
    df["customer_id"] = df["customer_id"].astype("Int64").astype(str)
    return df[list(COLUMN_RENAME.values())]


def write_to_db(df: pd.DataFrame) -> None:
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        print(f"Loading {len(df):,} rows into cloud database ...")
        engine = create_engine(database_url)
    else:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        db_path = PROCESSED_DIR / "warehouse.db"
        print(f"No DATABASE_URL set, loading {len(df):,} rows into local SQLite at {db_path} ...")
        engine = create_engine(f"sqlite:///{db_path}")

    df.to_sql("raw_transactions", engine, if_exists="replace", index=False, chunksize=10_000)
    print("Load complete.")


def main() -> None:
    xlsx_path = download_dataset()
    df = load_transactions(xlsx_path)
    write_to_db(df)


if __name__ == "__main__":
    main()
