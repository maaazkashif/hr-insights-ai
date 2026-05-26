"""
HR Insights AI Assistant
========================
A GenAI-powered assistant that lets HR stakeholders ask natural language
questions about employee attrition data and get instant, accurate answers.

Run with:
    streamlit run app.py
"""

import streamlit as st
import sqlite3
import json
import os
import re
from llm_query import generate_sql, generate_answer

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HR Insights AI",
    page_icon="🧠",
    layout="centered"
)

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
    <h1 style='text-align:center;'>🧠 HR Insights AI Assistant</h1>
    <p style='text-align:center; color:gray;'>
        Ask any question about employee attrition in plain English.
    </p>
    <hr/>
""", unsafe_allow_html=True)

# ── DB connection ────────────────────────────────────────────────────────────
DB_PATH = "hr_attrition.db"

def run_query(sql: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.execute(sql)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows, None
    except Exception as e:
        return None, str(e)

# ── Example questions ────────────────────────────────────────────────────────
EXAMPLES = [
    "What is the overall attrition rate?",
    "Which department has the highest attrition?",
    "How does overtime affect attrition?",
    "What is the average salary of employees who left?",
    "Which job role has the most attrition?",
    "How does tenure affect attrition rate?",
    "What percentage of leavers earned below $5,000/month?",
    "Compare job satisfaction between leavers and stayers",
]

st.markdown("#### 💡 Try an example")
cols = st.columns(2)
for i, example in enumerate(EXAMPLES):
    if cols[i % 2].button(example, use_container_width=True):
        st.session_state["question"] = example

# ── Input ────────────────────────────────────────────────────────────────────
st.markdown("#### 🔍 Ask your own question")
question = st.text_input(
    label="Question",
    placeholder="e.g. What is the attrition rate by education field?",
    value=st.session_state.get("question", ""),
    label_visibility="collapsed"
)

if st.button("Ask", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Please enter a question.")
    elif not os.path.exists(DB_PATH):
        st.error(f"Database not found: `{DB_PATH}`. Run `01_load_to_sqlite.py` first.")
    else:
        with st.spinner("Thinking..."):

            # Step 1 — Generate SQL
            sql, sql_error = generate_sql(question)

            if sql_error:
                st.error(f"Could not generate SQL: {sql_error}")
            else:
                # Step 2 — Run SQL
                results, db_error = run_query(sql)

                if db_error:
                    st.error(f"SQL execution error: {db_error}")
                    with st.expander("Generated SQL"):
                        st.code(sql, language="sql")
                else:
                    # Step 3 — Generate natural language answer
                    answer = generate_answer(question, sql, results)

                    # ── Display answer ───────────────────────────────────
                    st.markdown("---")
                    st.markdown("### 📊 Answer")
                    st.markdown(answer)

                    # ── Show data table ──────────────────────────────────
                    if results:
                        with st.expander("📋 View raw data"):
                            st.dataframe(results, use_container_width=True)

                    # ── Show SQL ─────────────────────────────────────────
                    with st.expander("🔎 View generated SQL"):
                        st.code(sql, language="sql")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:gray; font-size:12px;'>"
    "HR Insights AI · Built with Python, Streamlit, LLM, SQL · IBM HR Attrition Dataset"
    "</p>",
    unsafe_allow_html=True
)
