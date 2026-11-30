import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
frames = []
for d in ["semaglutide", "tirzepatide", "dulaglutide"]:
    path = os.path.join(ROOT, "01_Raw_Data", f"faers_{d}.csv")
    frames.append(pd.read_csv(path, dtype=str))
all_df = pd.concat(frames, ignore_index=True)

print("Rows per drug:\n", all_df["drug"].value_counts(), "\n")
print("Unique report IDs:", all_df["safetyreportid"].nunique(), "of", len(all_df))
multi = (all_df.groupby("safetyreportid")["drug"].nunique() > 1).sum()
print("Reports listed under more than one drug:", multi)
print("\nDuplicate flag values:\n", all_df["duplicate"].value_counts(dropna=False))
print("\nDrug role (1=suspect, 2=concomitant, 3=interacting):\n",
      all_df["target_roles"].value_counts(dropna=False).head(8))
print("\nSerious flag:\n", all_df["serious"].value_counts(dropna=False))
print("\nDate range:", all_df["receivedate"].min(), "to", all_df["receivedate"].max())
print("\nMissing values:\n", all_df.isna().sum())