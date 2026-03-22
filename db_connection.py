# core/db_connection.py

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from langchain_community.utilities import SQLDatabase

load_dotenv()

# ── Allowed tables (scopes LLM access — no system tables) ─────────────────
ALLOWED_TABLES = [
    "album", "artist", "customer", "employee", "genre",
    "invoice", "invoiceline", "mediatype", "playlist",
    "playlisttrack", "track"
]

# ── SQLAlchemy Engine ──────────────────────────────────────────────────────
def get_engine():
    """Creates SQLAlchemy engine from DATABASE_URL in .env"""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError("DATABASE_URL not set in .env")
    return create_engine(url, pool_pre_ping=True)


# ── LangChain DB Wrapper ───────────────────────────────────────────────────
def get_langchain_db() -> SQLDatabase:
    """
    Returns LangChain SQLDatabase scoped to allowed tables only.
    sample_rows_in_table_info=2 gives the LLM real data examples."""
    url = os.getenv("DATABASE_URL")
    if not url:                              # ← this is the fix
        raise ValueError("DATABASE_URL not set in .env")
    return SQLDatabase.from_uri(
        database_uri=url,                    # ← explicit keyword, guaranteed str
        include_tables=ALLOWED_TABLES,
        sample_rows_in_table_info=2
    )


# ── Health Check ───────────────────────────────────────────────────────────
def test_connection() -> bool:
    """Ping the database. Returns True if reachable."""
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        print(f"[DB ERROR] {e}")
        return False


if __name__ == "__main__":
    print("✅ Connected!" if test_connection() else "❌ Connection failed.")


