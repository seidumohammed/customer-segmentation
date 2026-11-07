"""
Execute the RFM SQL against the warehouse (local SQLite by default, or
DATABASE_URL if set) to build clean_transactions and customer_rfm.

Usage:
    python src/run_sql.py
"""

from pathlib import Path

from sqlalchemy import text

from db import get_engine, is_postgres

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"


def main() -> None:
    engine = get_engine(ROOT / "data" / "processed" / "warehouse.db")
    sql_file = "02_rfm_postgres.sql" if is_postgres(engine) else "02_rfm.sql"
    sql_path = SQL_DIR / sql_file

    print(f"Running {sql_path.name} against {engine.url.render_as_string(hide_password=True)} ...")
    script = sql_path.read_text()
    with engine.begin() as conn:
        for statement in script.split(";"):
            statement = statement.strip()
            if statement:
                conn.execute(text(statement))
    print("Done. clean_transactions and customer_rfm tables are ready.")


if __name__ == "__main__":
    main()
