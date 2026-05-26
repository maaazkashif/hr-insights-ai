"""
IBM HR Analytics — Step 1: Load CSV into SQLite Database
=========================================================
Run this first. It reads your CSV and creates a clean SQLite DB.

Usage:
    python 01_load_to_sqlite.py
    
Make sure 'WA_Fn-UseC_-HR-Employee-Attrition.csv' is in the same folder.
"""

import sqlite3
import pandas as pd
import os

# ── Config ─────────────────────────────────────────────────────────────────
CSV_FILE = "dataset.csv"
DB_FILE  = "hr_attrition.db"

# ── Load CSV ────────────────────────────────────────────────────────────────
print(f"📂 Loading dataset from: {CSV_FILE}")
df = pd.read_csv(CSV_FILE, sep='\t')

print(f"   ✅ Rows: {len(df):,}  |  Columns: {len(df.columns)}")

# ── Basic Cleaning ──────────────────────────────────────────────────────────
print("\n🔧 Cleaning data...")

# Standardise column names (snake_case)
df.columns = (
    df.columns
    .str.strip()
    .str.replace(r'(?<!^)(?=[A-Z])', '_', regex=True)
    .str.lower()
)

# Convert Attrition Yes/No → 1/0
df['attrition_flag'] = df['attrition'].map({'Yes': 1, 'No': 0})

# Convert OverTime Yes/No → 1/0
df['over_time_flag'] = df['over_time'].map({'Yes': 1, 'No': 0})

# Drop columns that are constants (add no analytical value)
constant_cols = [c for c in df.columns if df[c].nunique() == 1]
if constant_cols:
    print(f"   Dropping constant columns: {constant_cols}")
    df.drop(columns=constant_cols, inplace=True)

# Add tenure band
def tenure_band(yrs):
    if yrs <= 1:   return '0-1 yr'
    elif yrs <= 3: return '2-3 yrs'
    elif yrs <= 5: return '4-5 yrs'
    elif yrs <= 10:return '6-10 yrs'
    else:          return '10+ yrs'

df['tenure_band'] = df['years_at_company'].apply(tenure_band)

# Add age band
def age_band(age):
    if age < 25:   return 'Under 25'
    elif age < 35: return '25-34'
    elif age < 45: return '35-44'
    elif age < 55: return '45-54'
    else:          return '55+'

df['age_band'] = df['age'].apply(age_band)

# Add salary band
def salary_band(sal):
    if sal < 3000:   return 'Low (<3k)'
    elif sal < 6000: return 'Mid (3-6k)'
    elif sal < 10000:return 'High (6-10k)'
    else:            return 'Very High (10k+)'

df['salary_band'] = df['monthly_income'].apply(salary_band)

print(f"   ✅ Final shape: {df.shape}")
print(f"   ✅ Attrition rate: {df['attrition_flag'].mean()*100:.1f}%")

# ── Write to SQLite ─────────────────────────────────────────────────────────
print(f"\n💾 Writing to SQLite: {DB_FILE}")
conn = sqlite3.connect(DB_FILE)

df.to_sql('employees', conn, if_exists='replace', index=False)

# Verify
row_count = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
print(f"   ✅ Table 'employees' created with {row_count:,} rows")

conn.close()
print(f"\n🎉 Done! Database ready → {DB_FILE}")
print("   Next: run  02_sql_analysis.py")
