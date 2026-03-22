# run_once_cleanup.py

import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("DATABASE_URL")
if not url:
    raise ValueError("DATABASE_URL not set in .env")

engine = create_engine(url)

# Old capitalized tables to delete
OLD_TABLES = [
    "Album", "Artist", "Customer", "Employee", "Genre",
    "Invoice", "InvoiceLine", "MediaType", "Playlist",
    "PlaylistTrack", "Track"
]

print("\n🗑️  Dropping old capitalized tables...\n")
with engine.connect() as conn:
    for table in OLD_TABLES:
        try:
            conn.execute(text(f'DROP TABLE IF EXISTS "{table}" CASCADE;'))
            conn.commit()
            print(f"  ✅ Dropped → {table}")
        except Exception as e:
            print(f"  ❌ Failed → {table}: {e}")

print("\n✅ Cleanup done — run: python test.py\n")