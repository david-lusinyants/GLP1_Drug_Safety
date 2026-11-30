import os
import sqlite3

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")

reports = pd.read_csv(
    os.path.join(ROOT, "02_Cleaned_Data", "faers_reports.csv"), dtype={"safetyreportid": str}
)
mapping = pd.read_csv(os.path.join(ROOT, "02_Cleaned_Data", "reaction_categories.csv"))[
    ["reaction", "category"]
]
long = pd.read_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), dtype=str)

rc = long.merge(mapping, on="reaction", how="left")
print("Reaction rows with no category:", rc["category"].isna().sum())
rc = rc[["safetyreportid", "drug", "received_month", "category"]].drop_duplicates()

conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))
reports.to_sql("reports", conn, if_exists="replace", index=False)
rc.to_sql("report_categories", conn, if_exists="replace", index=False)
conn.execute("CREATE INDEX idx_rc ON report_categories (safetyreportid, drug)")
conn.commit()

print("\nReports per drug:")
print(pd.read_sql("SELECT drug, COUNT(*) AS reports FROM reports GROUP BY drug", conn))
print("\nReports per category:")
print(pd.read_sql(
    "SELECT category, COUNT(*) AS reports FROM report_categories GROUP BY category ORDER BY reports DESC",
    conn,
))
conn.close()