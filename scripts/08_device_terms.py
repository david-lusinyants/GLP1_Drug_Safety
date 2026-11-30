import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")

long = pd.read_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), dtype=str)
uniq = long.drop_duplicates(["safetyreportid", "drug", "reaction"])
counts = uniq["reaction"].value_counts()

pattern = (
    r"device|needle|\bpen\b|syringe|leak|container|cartridge|dose counter|"
    r"product quality|product storage|product physical|product label|product packaging"
)
hits = counts[counts.index.str.contains(pattern, case=False, regex=True)]
print("Terms that look like pen/device problems:")
print(hits.head(40))

print("\nTerms starting with 'Product':")
print(counts[counts.index.str.startswith("Product")].head(30))