import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))

print("=== Semaglutide: spike months vs. normal months ===")
print(pd.read_sql("""
SELECT CASE WHEN s.received_month IS NULL THEN 'normal months' ELSE 'spike months' END AS month_type,
  COUNT(*) AS reports,
  ROUND(100.0*AVG(r.country='US'),1) AS pct_us,
  ROUND(100.0*AVG(r.age_years IS NULL),1) AS pct_age_missing,
  ROUND(100.0*AVG(r.sex='Unknown'),1) AS pct_sex_unknown,
  ROUND(AVG(r.n_reactions),1) AS avg_reactions,
  ROUND(AVG(r.n_drugs),1) AS avg_drugs_listed,
  ROUND(100.0*AVG(r.has_earlier_versions),1) AS pct_updated_reports,
  ROUND(100.0*AVG(r.serious='Serious'),1) AS pct_serious
FROM reports r
LEFT JOIN spike_months s ON s.drug=r.drug AND s.received_month=r.received_month
WHERE r.drug='semaglutide'
GROUP BY month_type
""", conn).to_string(index=False))

reports = pd.read_sql("SELECT drug, brands FROM reports", conn)
for d in ["semaglutide", "tirzepatide", "dulaglutide"]:
    print(f"\n=== {d}: most common brand values ===")
    print(reports[reports["drug"] == d]["brands"].value_counts(dropna=False).head(12))

conn.close()