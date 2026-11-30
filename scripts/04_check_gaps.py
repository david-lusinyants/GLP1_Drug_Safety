import os
import time

import pandas as pd
import requests

BASE = "https://api.fda.gov/drug/event.json"
ROOT = os.path.join(os.path.dirname(__file__), "..")


def load_key():
    with open(os.path.join(ROOT, ".env")) as f:
        for line in f:
            if line.startswith("OPENFDA_KEY="):
                return line.strip().split("=", 1)[1]
    raise SystemExit("No OPENFDA_KEY found in .env")


KEY = load_key()


def api_total(search):
    r = requests.get(BASE, params={"api_key": KEY, "search": search, "limit": 1}, timeout=60)
    time.sleep(0.3)
    if r.status_code == 404:
        return 0
    return r.json()["meta"]["results"]["total"]


for d in ["semaglutide", "tirzepatide", "dulaglutide"]:
    df = pd.read_csv(os.path.join(ROOT, "01_Raw_Data", f"faers_{d}.csv"), dtype=str)
    name = f'patient.drug.openfda.generic_name:"{d}"'
    total_all = api_total(name)
    before_2018 = api_total(f"{name} AND receivedate:[19000101 TO 20171231]")
    print(
        f"{d}: downloaded {len(df)} | API total {total_all} | before 2018 {before_2018} "
        f"| unexplained gap {total_all - len(df) - before_2018} "
        f"| repeated report IDs in file {df['safetyreportid'].duplicated().sum()}"
    )