import calendar
import datetime as dt
import os
import time

import pandas as pd
import requests

BASE = "https://api.fda.gov/drug/event.json"
DRUGS = ["semaglutide", "tirzepatide", "dulaglutide"]
ROOT = os.path.join(os.path.dirname(__file__), "..")


def load_key():
    with open(os.path.join(ROOT, ".env")) as f:
        for line in f:
            if line.startswith("OPENFDA_KEY="):
                return line.strip().split("=", 1)[1]
    raise SystemExit("No OPENFDA_KEY found in .env")


KEY = load_key()


def month_windows(start_year=2018):
    today = dt.date.today()
    y, m = start_year, 1
    while (y, m) <= (today.year, today.month):
        last = calendar.monthrange(y, m)[1]
        yield f"{y}{m:02d}01", f"{y}{m:02d}{last:02d}"
        m += 1
        if m == 13:
            y, m = y + 1, 1


def get(params, expect_results):
    for attempt in range(6):
        r = requests.get(BASE, params=params, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404 and not expect_results:
            return None
        time.sleep(2 * (attempt + 1))
    raise SystemExit(f"Request failed: {r.status_code} {r.text[:200]}")


def api_total(search):
    data = get({"api_key": KEY, "search": search, "limit": 1}, expect_results=False)
    time.sleep(0.3)
    return 0 if data is None else data["meta"]["results"]["total"]


def flatten(rep, drug):
    p = rep.get("patient", {})
    drugs = p.get("drug", [])
    target = [
        d for d in drugs
        if drug in " ".join(d.get("openfda", {}).get("generic_name", [])).lower()
    ]
    roles = sorted({d.get("drugcharacterization") for d in target if d.get("drugcharacterization")})
    brands = sorted({b for d in target for b in d.get("openfda", {}).get("brand_name", [])})
    return {
        "safetyreportid": rep.get("safetyreportid"),
        "drug": drug,
        "receivedate": rep.get("receivedate"),
        "serious": rep.get("serious"),
        "duplicate": rep.get("duplicate"),
        "country": rep.get("occurcountry"),
        "sex": p.get("patientsex"),
        "age": p.get("patientonsetage"),
        "age_unit": p.get("patientonsetageunit"),
        "n_drugs": len(drugs),
        "target_roles": ";".join(roles),
        "brands": ";".join(brands),
        "reactions": ";".join(x.get("reactionmeddrapt", "") for x in p.get("reaction", [])),
    }


for drug in DRUGS:
    path = os.path.join(ROOT, "01_Raw_Data", f"faers_{drug}.csv")
    df = pd.read_csv(path, dtype=str)
    have = df["receivedate"].str[:6].value_counts().to_dict()
    repaired = 0
    for start, end in month_windows():
        ym = start[:6]
        search = f'patient.drug.openfda.generic_name:"{drug}" AND receivedate:[{start} TO {end}]'
        want = api_total(search)
        got = have.get(ym, 0)
        if want == got:
            continue
        print(f"{drug} {ym}: file has {got}, API has {want} -> re-downloading")
        if want > 26000:
            print("  WARNING: more than 26,000 reports in one month, cannot get them all")
        rows, skip = [], 0
        while skip < want and skip <= 25000:
            data = get(
                {"api_key": KEY, "search": search, "limit": 1000, "skip": skip},
                expect_results=True,
            )
            rows += [flatten(r, drug) for r in data["results"]]
            skip += 1000
            time.sleep(0.3)
        new = pd.DataFrame(rows)
        df = pd.concat([df[df["receivedate"].str[:6] != ym], new], ignore_index=True)
        repaired += 1
    if repaired:
        df.to_csv(path, index=False)
    print(f"{drug}: months repaired = {repaired}, rows now {len(df)}\n")