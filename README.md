# HR Insights AI Assistant

A GenAI-powered HR analytics assistant that lets non-technical stakeholders ask natural language questions about employee attrition data and receive instant, accurate answers — no SQL knowledge required.

---

## Demo

> **"Which department has the highest attrition rate?"**
> → *"The Sales department has the highest attrition rate at 20.6%, followed by Human Resources at 19.0% and Research & Development at 13.8%."*

> **"What percentage of leavers earned below $5,000/month?"**
> → *"69% of employees who left the company earned below $5,000 per month, suggesting compensation is a primary attrition driver."*

---

## Architecture

```
User Question (Natural Language)
        ↓
  LLM (Gemini) — generates SQL
        ↓
  SQLite — executes query against hr_attrition.db
        ↓
  LLM (Gemini) — converts results to plain English
        ↓
  Streamlit UI — displays answer + raw data + SQL
```

---

## Features

- **Natural language to SQL** — LLM translates any HR question into a valid SQLite query
- **Plain English answers** — results are summarised in business-friendly language
- **8 example questions** — one-click prompts to explore the dataset
- **Transparent output** — view generated SQL and raw data for every answer
- **50-question annotated dataset** — curated Q&A pairs for LLM evaluation and fine-tuning
- **Evaluation script** — automated testing of LLM output quality with accuracy scoring by category

---

## Project Files

| File | Description |
|------|-------------|
| `app.py` | Streamlit frontend — UI, routing, display |
| `llm_query.py` | LLM pipeline — SQL generation + answer generation |
| `evaluate.py` | Evaluation script — tests LLM against annotated dataset |
| `annotated_dataset.json` | 50 curated HR query-response pairs across 10 categories |
| `requirements.txt` | Python dependencies |

---

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/maaazkashif/hr-insights-ai
cd hr-insights-ai
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Add your Google AI Studio API key**
```bash
$env:GOOGLE_API_KEY = "your_key_here"
```

**4. Add the database**

Copy `hr_attrition.db` from the [workplace-hr-analytics](https://github.com/maaazkashif/workplace-hr-analytics) repo into this folder, or run:
```bash
python 01_load_to_sqlite.py
```

**5. Run the app**
```bash
streamlit run app.py
```

---

## Evaluation

Run the evaluation script to test LLM output quality across all 50 annotated questions:

```bash
python evaluate.py
```

Output includes pass/fail per question, accuracy score, and category breakdown. Results saved to `evaluation_results.json`.

---

## Dataset

The annotated dataset (`annotated_dataset.json`) contains 50 HR question-answer pairs across 10 categories:

| Category | Examples |
|----------|---------|
| overview | Overall attrition rate, total headcount |
| department | Attrition by department |
| compensation | Salary band, income comparisons |
| tenure | Years at company, first-year attrition |
| satisfaction | Job satisfaction, work-life balance |
| demographics | Age, gender, distance from home |
| overtime | Overtime impact on attrition |
| education | Education field and level |
| career | Promotions, companies worked |
| multi_factor | Combined filter questions (hard) |

---

## Tools & Technologies

| Tool | Purpose |
|------|---------|
| Python | Core language |
| Google Gemini API | LLM — SQL generation + answer generation |
| Streamlit | Frontend UI |
| SQLite | Structured data querying |
| SQL | Data analysis and transformation |

---

## Dataset Credit

IBM HR Analytics Attrition Dataset — [Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
