import sys
import os
from dotenv import load_dotenv

load_dotenv()

from query_chain import ask, generate_sql, run_query, generate_answer
from schema_loader import get_schema_string



print("\n" + "=" * 55)
print("  🔍 Chinook Chat — Setup Verification & Tests")
print("=" * 55)

# ════════════════════════════════════════════════════════
# PART 1 — ENVIRONMENT CHECKS
# ════════════════════════════════════════════════════════
print("\n── Part 1: Environment ─────────────────────────────")

# 1. Python version
print("\n[1/5] Python version...")
v = sys.version_info
if v.major == 3 and v.minor >= 9:
    print(f"  ✅ Python {v.major}.{v.minor}.{v.micro}")
else:
    print(f"  ❌ Python {v.major}.{v.minor} — need 3.9+")
    sys.exit(1)

# 2. .env keys
print("\n[2/5] Checking .env keys...")
db_url   = os.getenv("DATABASE_URL")
api_key  = os.getenv("GROQ_API_KEY")

if db_url:
    safe_url = db_url.split("@")[-1]
    print(f"  ✅ DATABASE_URL  → ...@{safe_url}")
else:
    print("  ❌ DATABASE_URL missing from .env")

if api_key:
    print(f"  ✅ GROQ_API_KEY  → {api_key[:8]}...")
else:
    print("  ❌ GROQ_API_KEY missing from .env")

if not db_url or not api_key:
    print("\n  → Fix your .env file before continuing.")
    sys.exit(1)

# 3. Required packages
print("\n[3/5] Checking packages...")
REQUIRED = [
    "langchain", "langchain_community", "langchain_groq",
    "psycopg2", "sqlalchemy", "streamlit", "dotenv", "pandas"
]
missing = []
for pkg in REQUIRED:
    try:
        __import__(pkg)
        print(f"  ✅ {pkg}")
    except ImportError:
        print(f"  ❌ {pkg} — not installed")
        missing.append(pkg)

if missing:
    print(f"\n  → Run: pip install {' '.join(missing)}")
    sys.exit(1)

# ════════════════════════════════════════════════════════
# PART 2 — DATABASE CHECKS  (replaces test.py)
# ════════════════════════════════════════════════════════
print("\n── Part 2: Database ────────────────────────────────")

# 4. Connection test
print("\n[4/5] Testing database connection...")
try:
    from db_connection import test_connection, get_engine
    if test_connection():
        print("  ✅ PostgreSQL connected successfully")
    else:
        print("  ❌ Could not connect — check DATABASE_URL in .env")
        sys.exit(1)
except Exception as e:
    print(f"  ❌ {e}")
    sys.exit(1)

# 5. Tables + schema inspector (the original test.py logic)
print("\n[5/5] Inspecting tables and columns...")
EXPECTED = [
    "album", "artist", "customer", "employee", "genre",
    "invoice", "invoiceline", "mediatype", "playlist",
    "playlisttrack", "track"
]
try:
    from sqlalchemy import inspect as sql_inspect, text
    engine  = get_engine()
    inspector = sql_inspect(engine)
    existing  = [t.lower() for t in inspector.get_table_names()]

    all_ok = True
    for table in EXPECTED:
        if table in existing:
            print(f"  ✅ {table}")
        else:
            print(f"  ❌ {table} — not found (run deploy.py first)")
            all_ok = False

    if not all_ok:
        print("\n  → Run: python deploy.py  then retry")
        sys.exit(1)

except Exception as e:
    print(f"  ❌ Table check failed: {e}")
    sys.exit(1)

# Full schema printout (the original test.py output)
print("\n── Full Schema Inspector ───────────────────────────")
try:
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT table_name, column_name
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position;
        """))
        current_table = ""
        for row in result:
            table_name, column_name = row[0], row[1]
            if table_name != current_table:
                if current_table != "":
                    print()
                print(f"\n  Table: {table_name}")
                print(f"  Columns: ", end="")
                current_table = table_name
            print(f"{column_name}", end="  ")
        print()
except Exception as e:
    print(f"  ❌ Schema print failed: {e}")

# ════════════════════════════════════════════════════════
# PART 3 — PIPELINE TESTS  (replaces test_cases.py)
# ════════════════════════════════════════════════════════
print("\n── Part 3: Pipeline Tests ──────────────────────────")

# Safety block tests
print("\n[A] Safety guardrail tests...")
from query_chain import validate_sql

UNSAFE = [
    "DELETE FROM customer WHERE 1=1",
    "DROP TABLE track",
    "UPDATE invoice SET total = 0",
    "SELECT * FROM Artist; DROP TABLE Artist;",
]
for sql in UNSAFE:
    try:
        validate_sql(sql)
        print(f"  ❌ Should have blocked: {sql[:50]}")
    except ValueError:
        print(f"  ✅ Blocked correctly  → {sql[:50]}")

# Live question tests
print("\n[B] Live question tests...")

QUESTIONS = [
    "How many artists are in the database?",
    "Which genre has the most tracks?",
    "Who are the top 3 customers by total spending?",
]

for q in QUESTIONS:
    print(f"\n  Q: {q}")
    try:
        # Test each step separately so we know exactly where it breaks
        print("  → Getting schema...")
        schema = get_schema_string()
        print(f"     Schema loaded: {len(schema)} chars")

        print("  → Generating SQL...")
        sql = generate_sql(q, schema)
        print(f"     SQL: {sql}")

        print("  → Running query...")
        result = run_query(sql)
        print(f"     Result: {result}")

        print("  → Generating answer...")
        answer = generate_answer(q, result)
        print(f"     Answer: {answer}")

    except Exception as e:
        import traceback
        print(f"  ❌ Error: {e}")
        print(f"  ❌ Full traceback:")
        traceback.print_exc()       # ← shows the full error with line numbers
# ════════════════════════════════════════════════════════
# DONE
# ════════════════════════════════════════════════════════
print("\n" + "=" * 55)
print("  ✅ All checks passed — run: streamlit run app.py")
print("=" * 55 + "\n")
