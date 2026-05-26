"""
LLM Query Pipeline — Google Gemini (Free via AI Studio)
========================================================
Handles two tasks:
1. generate_sql()    — converts natural language question into SQLite SQL
2. generate_answer() — converts SQL results into a plain English answer

"""

import os
import json
from google import genai

# ── Client ────────────────────────────────────────────────────────────────────
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
MODEL  = "gemini-2.0-flash"

# ── Database schema ───────────────────────────────────────────────────────────
DB_SCHEMA = """
Table: employees
Key columns:
- Age (integer)
- Attrition (text: 'Yes' or 'No')
- attrition_flag (integer: 1 = left, 0 = stayed)
- BusinessTravel (text)
- Department (text: 'Sales', 'Research & Development', 'Human Resources')
- DistanceFromHome (integer, km)
- Education (integer: 1=Below College, 2=College, 3=Bachelor, 4=Master, 5=Doctor)
- EducationField (text)
- EnvironmentSatisfaction (integer: 1-4)
- Gender (text: 'Male' or 'Female')
- JobRole (text)
- JobSatisfaction (integer: 1=Low, 2=Medium, 3=High, 4=Very High)
- MonthlyIncome (integer)
- NumCompaniesWorked (integer)
- OverTime (text: 'Yes' or 'No')
- PercentSalaryHike (integer)
- PerformanceRating (integer: 1-4)
- TotalWorkingYears (integer)
- WorkLifeBalance (integer: 1=Bad, 2=Good, 3=Better, 4=Best)
- YearsAtCompany (integer)
- YearsInCurrentRole (integer)
- YearsSinceLastPromotion (integer)
- age_band (text: 'Under 25', '25-34', '35-44', '45-54', '55+')
- tenure_band (text: '0-1 yr', '2-3 yrs', '4-5 yrs', '6-10 yrs', '10+ yrs')
- salary_band (text: 'Low (<3k)', 'Mid (3-6k)', 'High (6-10k)', 'Very High (10k+)')
"""

SQL_PROMPT_TEMPLATE = """
You are an expert SQL analyst. Convert the user's HR question into a valid SQLite SQL query.

Database schema:
{schema}

Rules:
- Return ONLY the raw SQL query, no explanation, no markdown, no backticks
- Always use ROUND(..., 1) for percentages and averages
- For attrition rate use: ROUND(AVG(attrition_flag) * 100, 1) AS attrition_rate_pct
- Use meaningful column aliases
- Limit results to 20 rows max unless counting totals
- Never use DROP, DELETE, INSERT, UPDATE or any destructive statement

Question: {question}
"""

ANSWER_PROMPT_TEMPLATE = """
You are an HR analytics expert. Write a clear, concise, business-friendly answer in 2-4 sentences.

Question: {question}

SQL used:
{sql}

Results:
{results}

Rules:
- Lead with the key insight or number
- Use plain English, no technical jargon
- Format percentages as X% and money as $X,XXX
- Do not mention SQL or technical details
"""


# ── Generate SQL ──────────────────────────────────────────────────────────────
def generate_sql(question: str) -> tuple:
    """Returns (sql_string, error). error is None on success."""
    try:
        prompt = SQL_PROMPT_TEMPLATE.format(schema=DB_SCHEMA, question=question)
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        sql = response.text.strip().strip("```sql").strip("```").strip()

        # Safety check
        forbidden = ["drop", "delete", "insert", "update", "alter", "create"]
        if any(kw in sql.lower() for kw in forbidden):
            return "", "Generated SQL contains forbidden operations."

        return sql, None

    except Exception as e:
        return "", str(e)


# ── Generate natural language answer ──────────────────────────────────────────
def generate_answer(question: str, sql: str, results: list) -> str:
    """Returns a plain English answer string."""
    try:
        results_str = json.dumps(results[:10], indent=2)
        prompt = ANSWER_PROMPT_TEMPLATE.format(
            question=question,
            sql=sql,
            results=results_str
        )
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text.strip()

    except Exception as e:
        if results:
            return f"Query returned {len(results)} result(s). See the raw data table below."
        return "No results found for your question."
