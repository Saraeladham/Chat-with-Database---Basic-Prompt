# core/schema_loader.py

from sqlalchemy import text
from db_connection import get_engine, get_langchain_db


# ── Inspector Query ────────────────────────────────────────────────────────
# This is the exact query from your instructor + test.py
INSPECTOR_QUERY = text("""
    SELECT table_name, column_name
    FROM information_schema.columns
    WHERE table_schema = 'public'
    ORDER BY table_name, ordinal_position;
""")


def get_raw_schema() -> dict[str, list[str]]:
    """
    Runs the inspector query and returns:
    { "album": ["AlbumId", "Title", "ArtistId"], "artist": [...], ... }
    """
    schema = {}
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(INSPECTOR_QUERY)
        for row in result:
            table_name, column_name = row[0], row[1]
            if table_name not in schema:
                schema[table_name] = []
            schema[table_name].append(column_name)
    return schema


def get_schema_string() -> str:
    """
    Returns schema as a formatted string for injection into LLM prompts.
    Example output:
        Table: album
        Columns: AlbumId, Title, ArtistId
        Table: artist
        Columns: ArtistId, Name
    """
    schema = get_raw_schema()
    lines = []
    for table, columns in schema.items():
        lines.append(f"Table: {table}")
        lines.append(f"Columns: {', '.join(columns)}")
        lines.append("")   # blank line between tables
    return "\n".join(lines)


def get_schema_summary() -> str:
    """
    Compact summary for Streamlit sidebar display.
    """
    schema = get_raw_schema()
    lines = ["📋 Available Tables:\n"]
    for table, columns in schema.items():
        lines.append(f"  • {table.capitalize()} ({len(columns)} columns)")
    return "\n".join(lines)


def get_langchain_schema() -> str:
    """LangChain's built-in schema with sample rows — richer context for LLM."""
    db = get_langchain_db()
    return db.get_table_info()


if __name__ == "__main__":
    print(get_schema_string())