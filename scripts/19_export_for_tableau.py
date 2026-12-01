import os
import sqlite3

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT = os.path.join(ROOT, "04_Dashboard")
os.makedirs(OUT, exist_ok=True)
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))
LABEL = """CASE WHEN r.brands='UNBRANDED' THEN 'UNBRANDED (' || r.drug || ')'
WHEN r.brands LIKE '%;%' THEN 'MULTIPLE BRANDS (' || r.drug || ')'
ELSE r.brands END"""

BUCKET = {
    "Pen & device problems": "Pen & device",
    "Product storage, label & packaging": "Pen & device",
    "Dosing & use errors": "How it was used",
    "Off-label use": "How it was used",
}


def bucket(cat):
    if cat == "Other":
        return "Other"
    return BUCKET.get(cat, "What the drug does")


# spike months (semaglutide only)
sp = pd.read_sql("SELECT * FROM spike_months", conn)
col = next((c for c in sp.columns if "month" in c.lower()), sp.columns[0])
spike = set(sp[col].astype(str))

# 1. monthly counts
m = pd.read_sql("""
SELECT received_month, drug, COUNT(*) AS reports,
       SUM(serious='Serious') AS serious_reports
FROM reports GROUP BY received_month, drug ORDER BY received_month, drug
""", conn)
m["is_spike_month"] = ((m["drug"] == "semaglutide") & m["received_month"].astype(str).isin(spike)).astype(int)
m["complete_month"] = (m["received_month"].astype(str) <= "2026-08").astype(int)
m.to_csv(os.path.join(OUT, "monthly_by_drug.csv"), index=False)

# 2. category by month
c = pd.read_sql("""
SELECT received_month, drug, category, COUNT(*) AS reports
FROM report_categories GROUP BY received_month, drug, category
""", conn)
c["bucket"] = c["category"].map(bucket)
c["complete_month"] = (c["received_month"].astype(str) <= "2026-08").astype(int)
c.to_csv(os.path.join(OUT, "category_by_month.csv"), index=False)


def flag(cat, name):
    return f"""LEFT JOIN (SELECT DISTINCT safetyreportid, drug, 1 AS k FROM report_categories
               WHERE category='{cat}') {name}
               ON {name}.safetyreportid=r.safetyreportid AND {name}.drug=r.drug"""


# 3. brand summary
b = pd.read_sql(f"""
SELECT {LABEL} AS brand, r.drug, COUNT(*) AS reports,
  ROUND(100.0*SUM(d.k IS NOT NULL)/COUNT(*),1) AS dosing_err_pct,
  ROUND(100.0*SUM(p.k IS NOT NULL)/COUNT(*),1) AS pen_device_pct,
  ROUND(100.0*SUM(i.k IS NOT NULL)/COUNT(*),1) AS injection_site_pct,
  ROUND(100.0*SUM(r.serious='Serious')/COUNT(*),1) AS serious_pct
FROM reports r
{flag('Dosing & use errors','d')}
{flag('Pen & device problems','p')}
{flag('Injection site reactions','i')}
GROUP BY {LABEL}, r.drug ORDER BY reports DESC
""", conn)
b.to_csv(os.path.join(OUT, "brand_summary.csv"), index=False)

# 4. pen/device share by brand and year
y = pd.read_sql(f"""
SELECT {LABEL} AS brand, r.received_year AS year, COUNT(*) AS reports,
  SUM(p.k IS NOT NULL) AS pen_device_reports,
  ROUND(100.0*SUM(p.k IS NOT NULL)/COUNT(*),1) AS pen_device_pct
FROM reports r
{flag('Pen & device problems','p')}
GROUP BY {LABEL}, r.received_year ORDER BY r.brands, r.received_year
""", conn)
y.to_csv(os.path.join(OUT, "brand_year_pen_device.csv"), index=False)
conn.close()

for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    print(f"{f:<32}{os.path.getsize(p)/1024:>8.0f} KB")
print("\nspike column used:", col, "| spike months:", len(spike))
print("buckets:\n", c.groupby("bucket")["reports"].sum().to_string())