import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
DRUGS = ["semaglutide", "tirzepatide", "dulaglutide"]

raw = pd.concat(
        [pd.read_csv(os.path.join(ROOT, "01_Raw_Data", f"faers_v2_{d}.csv"), dtype=str) for d in DRUGS],
    ignore_index=True,
)
print("Raw rows:", len(raw))

# Keep only rows where the drug was reported as a suspect (role 1)
df = raw[raw["target_roles"].fillna("").str.contains(r"(?:^|;)1(?:;|$)")].copy()
print("Suspect-role rows kept:", len(df), "| dropped:", len(raw) - len(df))

df["received_date"] = pd.to_datetime(df["receivedate"], format="%Y%m%d")
df["received_month"] = df["received_date"].dt.strftime("%Y-%m")
df["received_year"] = df["received_date"].dt.year
df["serious"] = df["serious"].map({"1": "Serious", "2": "Not serious"}).fillna("Unknown")
df["sex"] = df["sex"].map({"1": "Male", "2": "Female"}).fillna("Unknown")
df["country"] = df["country"].fillna("Unknown")
df["has_earlier_versions"] = df["duplicate"].eq("1")

# Convert age to years (800=decade, 801=year, 802=month, 803=week, 804=day, 805=hour)
factor = {"800": 10, "801": 1, "802": 1 / 12, "803": 1 / 52.1775, "804": 1 / 365.25, "805": 1 / 8766}
df["age_years"] = (pd.to_numeric(df["age"], errors="coerce") * df["age_unit"].map(factor)).round(1)
df["age_years"] = df["age_years"].where(df["age_years"].between(0, 110))

df["n_reactions"] = df["reactions"].fillna("").apply(lambda s: len([x for x in s.split(";") if x]))

# One row per report-reaction, kept out of GitHub because of its size
long = df[["safetyreportid", "drug", "received_month", "reactions"]].copy()
long["reaction"] = long["reactions"].fillna("").str.split(";")
long = long.explode("reaction")
long["reaction"] = long["reaction"].str.strip()
long = long[long["reaction"] != ""].drop(columns="reactions")

out = df[[
    "safetyreportid", "drug", "brands", "received_date", "received_month", "received_year",
    "serious", "country", "sex", "age_years", "n_drugs", "n_reactions", "has_earlier_versions",
]]
out.to_csv(os.path.join(ROOT, "02_Cleaned_Data", "faers_reports.csv"), index=False)
long.to_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), index=False)

print("\nRows per drug:\n", out["drug"].value_counts())
print("\nUnique reports overall:", out["safetyreportid"].nunique())
print("Age missing:", round(out["age_years"].isna().mean() * 100, 1), "%")
print("Reports with zero reactions listed:", (out["n_reactions"] == 0).sum())
print("Reaction rows:", len(long), "| distinct reaction terms:", long["reaction"].nunique())
print("\nSerious:\n", out["serious"].value_counts())