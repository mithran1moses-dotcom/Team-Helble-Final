"""
01c_download_fdic_holders.py

Downloads, for every FDIC-insured bank on 12/31/2022, its holding company's
RSSD (RSSDHCR) and its parent bank, if any (PARCERT), from the FDIC BankFind API.
code/01d uses it to find each listed holding company's bank subsidiaries for the
v1 full sample (DECISIONS.md, "v1 full sample"). Public data, no login.

Source : https://api.fdic.gov/banks/financials  (REPDTE 20221231)
Output : inputs/links/raw/fdic_financials_20221231.csv   (git-ignored; re-run to rebuild)
         inputs/links/raw/fdic_financials_20221231.provenance.txt
"""

import json
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "inputs" / "links" / "raw" / "fdic_financials_20221231.csv"
API = "https://api.fdic.gov/banks/financials"
FIELDS = "CERT,NAME,RSSDHCR,NAMEHCR,PARCERT,ASSET,STALP,REPDTE"

# 1. One request returns every bank (about 4,800; the API allows up to 10,000 rows).
#    The FDIC site rejects requests without a browser-like User-Agent.
query = urllib.parse.urlencode({"filters": "REPDTE:20221231", "fields": FIELDS, "limit": 10000})
request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": "Mozilla/5.0 (course project)"})
with urllib.request.urlopen(request, timeout=120) as response:
    reply = json.load(response)
rows = pd.DataFrame([r["data"] for r in reply["data"]])

# 2. Check we got every bank and that CERT is a unique key.
assert len(rows) == reply["meta"]["total"], (len(rows), reply["meta"]["total"])
assert rows["CERT"].is_unique and (rows["REPDTE"].astype(str) == "20221231").all()

# 3. Save, with a provenance note.
OUT.parent.mkdir(parents=True, exist_ok=True)
rows.to_csv(OUT, index=False)
OUT.with_suffix(".provenance.txt").write_text(
    f"Source: {API}?filters=REPDTE:20221231&fields={FIELDS}\nDownloaded: {date.today()}\nRows: {len(rows)}\n")
print(f"Wrote {OUT.relative_to(ROOT)} ({len(rows)} banks)")
