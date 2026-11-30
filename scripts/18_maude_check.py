import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..")

key = None
with open(os.path.join(ROOT, ".env")) as f:
    for line in f:
        if line.startswith("OPENFDA_KEY="):
            key = line.strip().split("=", 1)[1]


def total(search):
    params = urllib.parse.urlencode({"api_key": key, "search": search, "limit": 1})
    url = "https://api.fda.gov/device/event.json?" + params
    try:
        with urllib.request.urlopen(url) as r:
            return json.load(r)["meta"]["results"]["total"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        raise


terms = ["OZEMPIC", "WEGOVY", "RYBELSUS", "MOUNJARO", "ZEPBOUND", "TRULICITY",
         "SEMAGLUTIDE", "TIRZEPATIDE", "DULAGLUTIDE"]

print(f"{'term':<14}{'device brand name':>20}{'device generic name':>22}{'mentioned in report text':>26}")
for t in terms:
    a = total(f'device.brand_name:"{t}"')
    time.sleep(0.3)
    b = total(f'device.generic_name:"{t}"')
    time.sleep(0.3)
    c = total(f'mdr_text.text:"{t}"')
    time.sleep(0.3)
    print(f"{t:<14}{a:>20,}{b:>22,}{c:>26,}")