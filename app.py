# app.py

import sys
import os
sys.path.append(os.path.dirname(__file__))

import streamlit as st
from db_connection import test_connection
from schema_loader import get_schema_summary
from query_chain import ask

# ── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Chinook DB Chat",
    page_icon="🎵",
    layout="wide"
)

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🎵 Chinook Chat")
    st.caption("Powered by llama-3.3-70b-versatile")
    st.divider()

    st.subheader("🔌 Connection")
    if test_connection():
        st.success("PostgreSQL Connected ✅")
    else:
        st.error("Connection failed — check .env")
        st.stop()

    st.divider()
    st.subheader("🗂️ Schema")
    with st.expander("View Tables"):
        st.text(get_schema_summary())

    st.divider()
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.caption("LangChain · Groq · Railway · Streamlit")

    st.divider()
    st.caption("Built with LangChain + Streamlit\nDB: Railway PostgreSQL")

# ── Main Area ──────────────────────────────────────────────────────────────
st.title("💬 Chat with Chinook Music Database")
st.caption("Ask anything about artists, albums, tracks, customers, or invoices.")

# Example questions
with st.expander("💡 Try These Examples"):
    examples = [
        "Who are the top 5 customers by total spending?",
        "Which genre has the most tracks?",
        "List invoices issued in 2013",
        "What is the average invoice total by country?",
        "How many tracks are in each playlist?",
        "If we increased the price of the top 5 best-selling tracks by 10%, what would the new total revenue be?",
        "What are the top 10 best-selling tracks?",
        "Find all customers from Canada"
    ]
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        if cols[i % 2].button(ex, key=f"ex_{i}"):
            st.session_state["prefill"] = ex

st.divider()

# ── Chat History ───────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sql" in msg:
            with st.expander("🔍 View Generated SQL"):
                st.code(msg["sql"], language="sql")

# ── Input ──────────────────────────────────────────────────────────────────
prefill = st.session_state.pop("prefill", "")
question = st.chat_input("Ask a question about the music database...") or prefill

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = ask(question) 
                st.markdown(response)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "sql": response["sql"]
                })
            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"Unexpected error: {e}")