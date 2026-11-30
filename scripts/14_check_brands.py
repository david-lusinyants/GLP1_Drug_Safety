import os
import time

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


def total(search):
    r = requests.get(BASE, params={"api_key": KEY, "search": search, "limit": 1}, timeout=60)
    time.sleep(0.3)
    if r.status_code == 404:
        return 0
    return r.json()["meta"]["results"]["total"]


brands = [
    ("WEGOVY", "semaglutide"),
    ("OZEMPIC", "semaglutide"),
    ("RYBELSUS", "semaglutide"),
    ("MOUNJARO", "tirzepatide"),
    ("ZEPBOUND", "tirzepatide"),
    ("TRULICITY", "dulaglutide"),
]

print(f"{'brand name in report':<22}{'reports naming it':>20}{'also matched by generic name':>32}")
for brand, generic in brands:
    named = total(f'patient.drug.medicinalproduct:"{brand}"')
    matched = total(
        f'patient.drug.medicinalproduct:"{brand}" AND patient.drug.openfda.generic_name:"{generic}"'
    )
    print(f"{brand:<22}{named:>20}{matched:>32}")