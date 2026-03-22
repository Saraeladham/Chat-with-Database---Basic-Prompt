# prompt_templates.py

from langchain_core.prompts import PromptTemplate

# ── SQL Generation Prompt ──────────────────────────────────────────────────
SQL_PROMPT = PromptTemplate.from_template("""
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

# ── Answer Prompt ──────────────────────────────────────────────────────────
ANSWER_PROMPT = PromptTemplate.from_template("""
You are a helpful assistant presenting database results to a user.

Question: {question}
Database Result: {result}

Write a clear friendly answer in plain English.
Use bullet points for lists.
Include specific names and numbers from the result.
Do not mention SQL or technical terms.
If the result is empty say "No results were found."

Answer:
""")