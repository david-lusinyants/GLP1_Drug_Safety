import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))

sql = """
WITH base AS (
  SELECT safetyreportid, drug, serious,
         CASE WHEN brands LIKE '%;%' THEN 'MULTIPLE BRANDS' ELSE brands END AS brand
  FROM reports
),
dos AS (SELECT safetyreportid, drug FROM report_categories WHERE category='Dosing & use errors'),
dev AS (SELECT safetyreportid, drug FROM report_categories WHERE category='Pen & device problems'),
inj AS (SELECT safetyreportid, drug FROM report_categories WHERE category='Injection site reactions')
SELECT b.drug, b.brand, COUNT(*) AS reports,
  ROUND(100.0*SUM(dos.safetyreportid IS NOT NULL)/COUNT(*),1) AS dosing_err_pct,
  ROUND(100.0*SUM(dev.safetyreportid IS NOT NULL)/COUNT(*),1) AS pen_device_pct,
  ROUND(100.0*SUM(inj.safetyreportid IS NOT NULL)/COUNT(*),1) AS injection_site_pct,
  ROUND(100.0*SUM(b.serious='Serious')/COUNT(*),1) AS serious_pct
FROM base b
LEFT JOIN dos ON dos.safetyreportid=b.safetyreportid AND dos.drug=b.drug
LEFT JOIN dev ON dev.safetyreportid=b.safetyreportid AND dev.drug=b.drug
LEFT JOIN inj ON inj.safetyreportid=b.safetyreportid AND inj.drug=b.drug
GROUP BY b.drug, b.brand
ORDER BY b.drug, reports DESC
"""
print(pd.read_sql(sql, conn).to_string(index=False))
conn.close()