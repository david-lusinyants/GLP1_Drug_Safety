import os
import re

import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")

# Each term goes into the FIRST category whose pattern matches
RULES = [
    ("Pen & device problems", r"device|needle|syringe|dose counter"),
    ("Product storage, label & packaging",
     r"product storage|product label|product packaging|product quality|product container|"
     r"product physical|liquid product|product leakage|product tampering"),
    ("Injection site reactions", r"^injection"),
    ("Dosing & use errors",
     r"incorrect dose|extra dose|dose omission|inappropriate schedule|underdose|overdose|wrong dose|"
     r"wrong technique|dose confusion|product use issue|product administration|administered at inappropriate|"
     r"dispensing|prescribing|medication error|intentional product misuse|incorrect route|wrong drug|product use complaint"),
    ("Off-label use", r"off label|unapproved indication"),
    ("Lack of effect, glucose or weight rise",
     r"drug ineffective|blood glucose increased|glycosylated haemoglobin increased|hyperglyc|"
     r"weight increased|weight loss poor|therapeutic response|treatment failure"),
    ("Low blood sugar", r"hypoglyc|blood glucose decreased"),
    ("Appetite, hunger & weight loss",
     r"appetite|hunger|satiety|food aversion|feeding disorder|weight decreased|craving|hypophagia"),
    ("Pancreas & gallbladder", r"pancreat|cholelith|cholecyst|gallbladder|biliary|gallstone"),
    ("Digestive",
     r"nausea|vomit|diarrh|constipat|abdominal|dyspepsia|eructation|gastr|flatul|reflux|retching|bowel|"
     r"stomach|intestin|ileus"),
    ("Eyes & vision", r"vision|visual|retin|optic|blind|\beye|macul|diplopia"),
    ("Skin, hair & allergy",
     r"alopecia|hair|rash|prurit|urticaria|hypersens|skin|angioedema|erythema|swelling"),
    ("Mood & sleep", r"anxi|depress|insomnia|emotional|mood|suicid|panic|irritab"),
    ("Pain, muscle & joints", r"^pain$|pain in|back pain|neck pain|arthralgia|myalgia|muscle|joint"),
    ("Infection & breathing", r"dyspn|cough|covid|nasopharyng|pneumon|infection|influenza|respir"),
    ("Heart & blood pressure",
     r"palpitat|heart rate|tachycard|bradycard|chest pain|blood pressure|hypertens|hypotens|"
     r"syncope|cerebrovascular|myocardial|cardiac|atrial"),
    ("General symptoms", r"fatigue|malaise|asthenia|headache|dizz|illness|lethargy|feeling abnormal"),
    ("Dehydration & kidney", r"dehydrat|kidney|renal"),
]


def categorize(term):
    t = term.lower()
    for category, pattern in RULES:
        if re.search(pattern, t):
            return category
    return "Other"


long = pd.read_csv(os.path.join(ROOT, "03_Analysis", "faers_reactions_long.csv"), dtype=str)
uniq = long.drop_duplicates(["safetyreportid", "drug", "reaction"])

terms = uniq["reaction"].value_counts().rename_axis("reaction").reset_index(name="reports")
terms["category"] = terms["reaction"].apply(categorize)
terms.to_csv(os.path.join(ROOT, "02_Cleaned_Data", "reaction_categories.csv"), index=False)

by_cat = terms.groupby("category")["reports"].sum().sort_values(ascending=False)
print("Share of reaction mentions by category (%):")
print((by_cat / by_cat.sum() * 100).round(1))
print("\nDistinct terms per category:")
print(terms["category"].value_counts())
print("\nTop 30 terms left in Other:")
print(terms[terms["category"] == "Other"].head(30)[["reaction", "reports"]].to_string(index=False))