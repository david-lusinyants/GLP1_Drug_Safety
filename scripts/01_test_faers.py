import requests

BASE = "https://api.fda.gov/drug/event.json"
drugs = ["semaglutide", "tirzepatide", "dulaglutide"]

for d in drugs:
    r = requests.get(
        BASE,
        params={"search": f'patient.drug.openfda.generic_name:"{d}"', "limit": 1},
    )
    data = r.json()
    total = data.get("meta", {}).get("results", {}).get("total")
    print(d, "| status:", r.status_code, "| total reports:", total)

sample = data["results"][0]
print("\nTop-level fields:", list(sample.keys()))
print("\nFirst 3 reactions:", sample["patient"]["reaction"][:3])