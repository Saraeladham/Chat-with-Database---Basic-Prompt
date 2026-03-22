# query_chain.py

import os
import re
from functools import lru_cache
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from sqlalchemy import text

from db_connection import get_langchain_db
from schema_loader import get_schema_string
from prompt_templates import SQL_PROMPT, ANSWER_PROMPT

load_dotenv()

# ── Table names exactly as stored in Railway ───────────────────────────────
DB_TABLES = [
    "album", "artist", "customer", "employee", "genre",
    "invoice", "invoiceline", "mediatype", "playlist",
    "playlisttrack", "track"
]

# ── LLM ────────────────────────────────────────────────────────────────────
def get_llm(temperature: float = 0.0) -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not set in .env")
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=temperature
    )

# ── SQL Prompt ─────────────────────────────────────────────────────────────
SQL_GEN_PROMPT = PromptTemplate.from_template("""
You are a PostgreSQL expert. Write a single valid PostgreSQL SELECT query.
Given the database schema and question.

CRITICAL: Every table and column name MUST be written in lowercase.
Do NOT capitalize anything. Do NOT use quotes around any name.

Rules:
- ALL table names and column names are strictly lowercase.
- Use ONLY tables and columns from the schema below.
- Never capitalize any table or column name.
- Do NOT quote or capitalize any identifier.
- Only write SELECT statements.
- Return ONLY the raw SQL query, nothing else. No markdown, no explanation.

Schema:
{schema}

Question: {question}

SQL:
""")

# ── Safety ─────────────────────────────────────────────────────────────────
BLOCKED = re.compile(
    r"\b(update|delete|insert|drop|alter|truncate|create|"
    r"replace|grant|revoke|exec|execute|pg_sleep)\b",
    re.IGNORECASE
)

def validate_sql(sql: str) -> str:
    if BLOCKED.search(sql):
        raise ValueError("⛔ Blocked: Query contains unsafe SQL operations.")
    if sql.count(";") > 1:
        raise ValueError("⛔ Blocked: Multiple SQL statements detected.")
    return sql

# ── SQL Cleaner ────────────────────────────────────────────────────────────
def extract_sql(text: str) -> str:
    text = re.sub(r"```(?:sql)?\s*", "", text)
    text = text.replace("```", "")
    if "SQL:" in text:
        text = text.split("SQL:")[-1]
    match = re.search(
        r"(select\s.+?)(?:\n\n|answer:|step \d|$)",
        text, re.IGNORECASE | re.DOTALL
    )
    if match:
        return match.group(1).strip()
    return text.strip()

# # ── Table Name Quoter ──────────────────────────────────────────────────────
# def quote_table_names(sql: str) -> str:
#     for table in DB_TABLES:
#         sql = re.sub(
#             rf'(?<!")\b{table}\b(?!")',
#             f'"{table}"',
#             sql
#         )
#     return sql

# ── Step 1: Generate SQL ───────────────────────────────────────────────────
def generate_sql(question: str, schema: str) -> str:
    llm = get_llm(temperature=0)
    chain = SQL_PROMPT | llm | StrOutputParser()
    raw = chain.invoke({"question": question, "schema": schema})
    sql = extract_sql(raw)
    # sql = quote_table_names(sql)
    validate_sql(sql)
    return sql

# ── Step 2: Run Query ──────────────────────────────────────────────────────
def run_query(sql: str) -> str:
    db = get_langchain_db()
    try:
        result = db.run(sql)
        # ← if result is empty string or None, say so explicitly
        if not result or str(result).strip() == "":
            return "No results found."
        return str(result)
    except Exception as e:
        return f"Query error: {str(e)}"

# ── Step 3: Generate Answer ────────────────────────────────────────────────
def generate_answer(question: str, result: str) -> str:
    # ← guard: if result is a query error, skip LLM and return directly
    if result.startswith("Query error"):
        return f"The query encountered an error: {result}"

    llm = get_llm(temperature=0)
    chain = ANSWER_PROMPT | llm | StrOutputParser()
    answer = chain.invoke({
        "question": question,
        "result": result          # ← result goes in here
    })
    return answer

# ── Main Entry Point ───────────────────────────────────────────────────────
def ask(question: str) -> dict:
    schema = get_schema_string()

    # Step 1 — Generate SQL
    sql = generate_sql(question, schema)

    # Step 2 — Execute against DB
    result = run_query(sql)

    # Step 3 — Generate natural language answer
    answer = generate_answer(question, result)

    return {
        "sql":    sql,
        "result": result,
        "answer": answer
    }