"""
Shared database connection helper.

Reads DATABASE_URL from the environment (or a .env file in the project root)
and returns a SQLAlchemy engine. Falls back to a local SQLite file when
DATABASE_URL isn't set, so the pipeline still runs with zero infra.

Connection strings from Neon/Supabase come as `postgresql://...` or
`postgres://...`, which SQLAlchemy defaults to the psycopg2 driver -- we
install psycopg (v3) instead, so the scheme is rewritten to
`postgresql+psycopg://...` here.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _normalize(url: str) -> str:
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


def get_engine(sqlite_path: Path) -> Engine:
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        return create_engine(_normalize(database_url))
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(f"sqlite:///{sqlite_path}")


def is_postgres(engine: Engine) -> bool:
    return engine.dialect.name == "postgresql"
