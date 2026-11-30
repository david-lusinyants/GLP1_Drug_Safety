import math
import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)

ROOT = os.path.join(os.path.dirname(__file__), "..")
conn = sqlite3.connect(os.path.join(ROOT, "03_Analysis", "glp1.db"))

reports = pd.read_sql("SELECT safetyreportid, drug, received_month FROM reports", conn)
rc = pd.read_sql("SELECT DISTINCT safetyreportid, drug, received_month, category FROM report_categories", conn)
sp = pd.read_sql("SELECT * FROM spike_months", conn)
col = next((c for c in sp.columns if "month" in c.lower()), sp.columns[0])
spike = set(sp[col].astype(str))


def drop_spikes(df):
    bad = (df["drug"] == "semaglutide") & df["received_month"].astype(str).isin(spike)
    return df[~bad]


def prr_table(label, r, k):
    n = r.groupby("drug").size()
    cnt = k.groupby(["drug", "category"]).size().unstack(fill_value=0)
    rows = []
    for drug in n.index:
        others = [d for d in n.index if d != drug]
        n1, n2 = n[drug], n[others].sum()
        for cat in cnt.columns:
            a, c = cnt.loc[drug, cat], cnt.loc[others, cat].sum()
            if a == 0 or c == 0:
                continue
            prr = (a / n1) / (c / n2)
            se = math.sqrt(1 / a - 1 / n1 + 1 / c - 1 / n2)
            rows.append({
                "analysis": label, "drug": drug, "category": cat,
                "reports_with_category": a, "drug_reports": n1,
                "comparator_with_category": c, "comparator_reports": n2,
                "prr": prr,
                "ci_low": math.exp(math.log(prr) - 1.96 * se),
                "ci_high": math.exp(math.log(prr) + 1.96 * se),
            })
    return pd.DataFrame(rows)


allm = prr_table("all months", reports, rc)
nosp = prr_table("excluding semaglutide spike months", drop_spikes(reports), drop_spikes(rc))
out = pd.concat([allm, nosp])
out.round(3).to_csv(os.path.join(ROOT, "04_Dashboard", "prr_results.csv"), index=False)

keep = ["Dosing & use errors", "Injection site reactions", "Pen & device problems",
        "Low blood sugar", "Pancreas & gallbladder", "Digestive", "Eyes & vision",
        "Lack of effect, glucose or weight rise", "Off-label use"]


def fmt(row):
    return f"{row.prr:.2f} ({row.ci_low:.2f}-{row.ci_high:.2f})"


a = allm[allm["category"].isin(keep)].copy()
a["all months"] = a.apply(fmt, axis=1)
b = nosp[nosp["category"].isin(keep)].copy()
b["no spike months"] = b.apply(fmt, axis=1)
t = a[["drug", "category", "all months"]].merge(b[["drug", "category", "no spike months"]], on=["drug", "category"])
print(t.sort_values(["drug", "category"]).to_string(index=False))
conn.close()