import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))


def q(title, sql):
    print(f"\n=== {title} ===")
    print(pd.read_sql(sql, conn).to_string(index=False))


q("1. Reports per year by drug (2026 is partial, through September)", """
SELECT received_year,
  SUM(CASE WHEN drug='semaglutide' THEN 1 ELSE 0 END) AS semaglutide,
  SUM(CASE WHEN drug='tirzepatide' THEN 1 ELSE 0 END) AS tirzepatide,
  SUM(CASE WHEN drug='dulaglutide' THEN 1 ELSE 0 END) AS dulaglutide
FROM reports GROUP BY received_year ORDER BY received_year
""")

q("2. Percent of each drug's reports mentioning each category", """
SELECT category,
  ROUND(100.0*SUM(CASE WHEN drug='semaglutide' THEN 1 ELSE 0 END)/(SELECT COUNT(*) FROM reports WHERE drug='semaglutide'),1) AS semaglutide_pct,
  ROUND(100.0*SUM(CASE WHEN drug='tirzepatide' THEN 1 ELSE 0 END)/(SELECT COUNT(*) FROM reports WHERE drug='tirzepatide'),1) AS tirzepatide_pct,
  ROUND(100.0*SUM(CASE WHEN drug='dulaglutide' THEN 1 ELSE 0 END)/(SELECT COUNT(*) FROM reports WHERE drug='dulaglutide'),1) AS dulaglutide_pct
FROM report_categories GROUP BY category ORDER BY COUNT(*) DESC
""")

q("3. Percent of reports marked serious, by drug", """
SELECT drug, COUNT(*) AS reports,
  ROUND(100.0*SUM(serious='Serious')/COUNT(*),1) AS serious_pct
FROM reports GROUP BY drug
""")

q("4. Percent serious within each category", """
SELECT rc.category, COUNT(*) AS reports,
  ROUND(100.0*SUM(r.serious='Serious')/COUNT(*),1) AS serious_pct
FROM report_categories rc
JOIN reports r ON r.safetyreportid=rc.safetyreportid AND r.drug=rc.drug
GROUP BY rc.category ORDER BY serious_pct DESC
""")

q("5. Dosing/use errors and pen/device problems by year (percent of that drug's reports)", """
SELECT r.drug, r.received_year, COUNT(*) AS reports,
  ROUND(100.0*SUM(dos.safetyreportid IS NOT NULL)/COUNT(*),1) AS dosing_error_pct,
  ROUND(100.0*SUM(dev.safetyreportid IS NOT NULL)/COUNT(*),1) AS pen_device_pct
FROM reports r
LEFT JOIN (SELECT safetyreportid, drug FROM report_categories WHERE category='Dosing & use errors') dos
  ON dos.safetyreportid=r.safetyreportid AND dos.drug=r.drug
LEFT JOIN (SELECT safetyreportid, drug FROM report_categories WHERE category='Pen, device & product problems') dev
  ON dev.safetyreportid=r.safetyreportid AND dev.drug=r.drug
WHERE r.received_year BETWEEN 2022 AND 2025
GROUP BY r.drug, r.received_year ORDER BY r.drug, r.received_year
""")

q("6. Busiest months per drug (possible batch filings)", """
SELECT drug, received_month, COUNT(*) AS reports FROM reports
WHERE drug='semaglutide' GROUP BY drug, received_month ORDER BY reports DESC LIMIT 6
""")

conn.close()