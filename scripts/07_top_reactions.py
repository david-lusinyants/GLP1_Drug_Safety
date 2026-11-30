import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")

long = pd.read_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), dtype=str)
reports = pd.read_csv(os.path.join(ROOT, "02_Cleaned_Data", "faers_reports.csv"), dtype=str)
n = reports["drug"].value_counts()

uniq = long.drop_duplicates(["safetyreportid", "drug", "reaction"])

print("Top 40 reaction terms (all three drugs):")
print(uniq["reaction"].value_counts().head(40))

for d in n.index:
    sub = uniq[uniq["drug"] == d]
    top = (sub["reaction"].value_counts().head(12) / n[d] * 100).round(1)
    print(f"\n{d}: top 12 terms, % of its {n[d]} reports")
    print(top)