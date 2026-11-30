import calendar
import datetime as dt
import os
import time

import pandas as pd
import requests

BASE = "https://api.fda.gov/drug/event.json"
DRUGS = ["semaglutide", "tirzepatide", "dulaglutide"]
NAMES = {
    "semaglutide": ["semaglutide", "ozempic", "wegovy", "rybelsus"],
    "tirzepatide": ["tirzepatide", "mounjaro", "zepbound"],
    "dulaglutide": ["dulaglutide", "trulicity"],
}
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


def entry_text(e):
    o = e.get("openfda", {})
    parts = o.get("generic_name", []) + o.get("brand_name", []) + [e.get("medicinalproduct", "")]
    return " ".join(parts).lower()


def flatten(rep, drug):
    p = rep.get("patient", {})
    drugs = p.get("drug", [])
    target = [d for d in drugs if any(n in entry_text(d) for n in NAMES[drug])]
    roles = sorted({d.get("drugcharacterization") for d in target if d.get("drugcharacterization")})
    brands = sorted({n.upper() for d in target for n in NAMES[drug] if n != drug and n in entry_text(d)})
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
        "brands": ";".join(brands) if brands else "UNBRANDED",
        "reactions": ";".join(x.get("reactionmeddrapt", "") for x in p.get("reaction", [])),
    }


for drug in DRUGS:
    path = os.path.join(ROOT, "01_Raw_Data", f"faers_v2_{drug}.csv")
    if os.path.exists(path):
        print(f"SKIP {drug}: already downloaded\n")
        continue
    terms = [f'patient.drug.medicinalproduct:"{n}"' for n in NAMES[drug]]
    terms.append(f'patient.drug.openfda.generic_name:"{drug}"')
    clause = "(" + " OR ".join(terms) + ")"
    rows, problems = [], 0
    for start, end in month_windows():
        search = f"{clause} AND receivedate:[{start} TO {end}]"
        want = api_total(search)
        if want == 0:
            continue
        if want > 26000:
            print(f"  WARNING: {drug} {start[:6]} has {want} reports, more than can be downloaded")
        month_rows, skip = [], 0
        while skip < want and skip <= 25000:
            data = get({"api_key": KEY, "search": search, "limit": 1000, "skip": skip}, expect_results=True)
            month_rows += [flatten(r, drug) for r in data["results"]]
            skip += 1000
            time.sleep(0.3)
        status = "OK" if len(month_rows) == want else f"MISMATCH (got {len(month_rows)})"
        if status != "OK":
            problems += 1
        rows += month_rows
        print(f"{drug} {start[:6]}: {want} {status}")
    pd.DataFrame(rows).to_csv(path, index=False)
    print(f"SAVED {path} ({len(rows)} rows, {problems} months with mismatches)\n")