import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))

long = pd.read_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), dtype=str)
mapping = pd.read_csv(os.path.join(ROOT, "02_Cleaned_Data", "reaction_categories.csv"))
dev_terms = set(mapping[mapping["category"] == "Pen & device problems"]["reaction"])
reports = pd.read_sql("SELECT safetyreportid, drug, brands FROM reports", conn)

d = long[long["reaction"].isin(dev_terms)].drop_duplicates(["safetyreportid", "drug", "reaction"])
d = d.merge(reports, on=["safetyreportid", "drug"])

for brand in ["WEGOVY", "OZEMPIC", "MOUNJARO", "ZEPBOUND", "TRULICITY"]:
    print(f"\n=== {brand}: most common pen/device terms (number of reports) ===")
    print(d[d["brands"] == brand]["reaction"].value_counts().head(6).to_string())

print("\n=== WEGOVY by year: share of reports with a pen/device term ===")
print(pd.read_sql("""
SELECT r.received_year, COUNT(*) AS reports,
  SUM(dev.safetyreportid IS NOT NULL) AS pen_device_reports,
  ROUND(100.0*SUM(dev.safetyreportid IS NOT NULL)/COUNT(*),1) AS pen_device_pct
FROM reports r
LEFT JOIN (SELECT safetyreportid, drug FROM report_categories WHERE category='Pen & device problems') dev
  ON dev.safetyreportid=r.safetyreportid AND dev.drug=r.drug
WHERE r.brands='WEGOVY'
GROUP BY r.received_year ORDER BY r.received_year
""", conn).to_string(index=False))
conn.close()