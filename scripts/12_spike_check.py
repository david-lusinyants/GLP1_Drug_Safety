import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))

monthly = pd.read_sql(
    "SELECT drug, received_month, COUNT(*) AS n FROM reports "
    "GROUP BY drug, received_month ORDER BY drug, received_month",
    conn,
)
monthly["neighbors"] = monthly.groupby("drug")["n"].transform(
    lambda s: (s.shift(1) + s.shift(-1)) / 2
)
# A spike = at least 200 reports and more than double the average of the months on either side
monthly["spike"] = (monthly["n"] >= 200) & (monthly["n"] > 2 * monthly["neighbors"])
spikes = monthly[monthly["spike"]][["drug", "received_month"]]

print("=== Flagged spike months ===")
print(monthly[monthly["spike"]][["drug", "received_month", "n", "neighbors"]].to_string(index=False))

spikes.to_sql("spike_months", conn, if_exists="replace", index=False)

print("\n=== Serious % by drug: all months vs. spike months removed ===")
print(pd.read_sql("""
SELECT r.drug,
  COUNT(*) AS reports_all,
  ROUND(100.0*SUM(r.serious='Serious')/COUNT(*),1) AS serious_all,
  SUM(s.received_month IS NULL) AS reports_without_spikes,
  ROUND(100.0*SUM(CASE WHEN s.received_month IS NULL AND r.serious='Serious' THEN 1 ELSE 0 END)
        /SUM(s.received_month IS NULL),1) AS serious_without_spikes
FROM reports r
LEFT JOIN spike_months s ON s.drug=r.drug AND s.received_month=r.received_month
GROUP BY r.drug
""", conn).to_string(index=False))

print("\n=== Semaglutide: % of reports per category, all months vs. spike months removed ===")
print(pd.read_sql("""
SELECT rc.category,
  ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM reports WHERE drug='semaglutide'),1) AS all_months_pct,
  ROUND(100.0*SUM(s.received_month IS NULL)/(
    SELECT COUNT(*) FROM reports r2
    LEFT JOIN spike_months s2 ON s2.drug=r2.drug AND s2.received_month=r2.received_month
    WHERE r2.drug='semaglutide' AND s2.received_month IS NULL),1) AS without_spikes_pct
FROM report_categories rc
LEFT JOIN spike_months s ON s.drug=rc.drug AND s.received_month=rc.received_month
WHERE rc.drug='semaglutide'
GROUP BY rc.category ORDER BY all_months_pct DESC
""", conn).to_string(index=False))

conn.commit()
conn.close()