"""
Execute the SQL files in sql/ against the warehouse (local SQLite by default,
or DATABASE_URL if set) to build clean_transactions and customer_rfm.

Usage:
    python src/run_sql.py
"""

import os
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"
SQL_FILES = ["02_rfm.sql"]  # 01_schema.sql only needed for a fresh Postgres instance


def get_engine():
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return create_engine(database_url)
    db_path = ROOT / "data" / "processed" / "warehouse.db"
    return create_engine(f"sqlite:///{db_path}")


def main() -> None:
    engine = get_engine()
    with engine.begin() as conn:
        for filename in SQL_FILES:
            sql_path = SQL_DIR / filename
            print(f"Running {sql_path.name} ...")
            script = sql_path.read_text()
            for statement in script.split(";"):
                statement = statement.strip()
                if statement:
                    conn.execute(text(statement))
    print("Done. clean_transactions and customer_rfm tables are ready.")


if __name__ == "__main__":
    main()
