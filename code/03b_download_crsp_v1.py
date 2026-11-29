"""
03b_download_crsp_v1.py

Pulls CRSP daily stock data from WRDS for the v1 full sample: every holding
company in outputs/v1_sample_frame.csv (filters 1-3, DECISIONS.md "v1 full
sample"), plus SPY, the market index. Jan 2022 to Jun 2023. Raw pull only: code/04b
picks each company's common stock and applies filters 4 and 5.

Companies are matched by CRSP PERMCO (from the NY Fed link file), never by ticker.
SPY is fixed by its PERMNO (84398) and checked against CRSP stocknames.

Needs a WRDS login. Run it yourself from the repo root:
    python code/03b_download_crsp_v1.py
It asks for your WRDS username and password and passes them straight to the
connection; nothing is written to disk. WRDS may send a Duo push to approve.

Input  : outputs/v1_sample_frame.csv          (code/02b)
Outputs (all git-ignored: the WRDS license forbids redistributing CRSP data):
         inputs/prices/crsp/v1_names.csv       crsp.stocknames rows for these PERMCOs and SPY
         inputs/prices/crsp/v1_dsf.csv         daily data (crsp.dsf): ret, prc, shrout, vol
         inputs/prices/crsp/v1_delist.csv      delisting returns (crsp.dsedelist)
         inputs/prices/crsp/v1_pull.provenance.txt
"""

import getpass
from datetime import date
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import wrds

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "inputs" / "prices" / "crsp"
START, END = "2022-01-01", "2023-06-30"
SPY_PERMNO = 84398

# 1. The PERMCOs to pull: every holding company that passed filters 1-3.
frame = pd.read_csv(ROOT / "outputs" / "v1_sample_frame.csv")
assert frame["permco"].is_unique and len(frame) > 0
permcos = ", ".join(str(int(p)) for p in frame["permco"])

# 2. Log in. Credentials are typed at the prompt and kept only in memory.
username = input("WRDS username: ").strip()
password = getpass.getpass("WRDS password: ")
db = wrds.Connection(wrds_username=username, wrds_password=password)
del password

# 3. Name records (ticker, share code, dates) overlapping the window.
names = db.raw_sql(f"""
    select permno, permco, ticker, comnam, shrcd, exchcd, namedt, nameenddt
    from crsp.stocknames
    where (permco in ({permcos}) or permno = {SPY_PERMNO})
      and namedt <= '{END}' and nameenddt >= '{START}'
""", date_cols=["namedt", "nameenddt"])
spy = names[names["permno"] == SPY_PERMNO]
assert len(spy) > 0 and (spy["ticker"] == "SPY").all(), f"PERMNO {SPY_PERMNO} is not SPY:\n{spy}"

# 4. Daily data for every common-share PERMNO (share code 10 or 11) of these
#    companies, and SPY. code/04b chooses one PERMNO per company.
common = names[names["shrcd"].isin([10, 11]) | (names["permno"] == SPY_PERMNO)]
permnos = ", ".join(str(int(p)) for p in sorted(set(common["permno"])))
dsf = db.raw_sql(f"""
    select permno, permco, date, ret, retx, prc, shrout, vol
    from crsp.dsf
    where permno in ({permnos}) and date between '{START}' and '{END}'
""", date_cols=["date"])
assert not dsf.duplicated(["permno", "date"]).any()

# 5. Delisting records (failed and merged banks).
delist = db.raw_sql(f"""
    select permno, dlstdt, dlstcd, dlret, dlretx, dlprc
    from crsp.dsedelist
    where permno in ({permnos})
""", date_cols=["dlstdt"])
db.close()

# 6. Save the raw pulls and a provenance note.
OUT.mkdir(parents=True, exist_ok=True)
names.to_csv(OUT / "v1_names.csv", index=False)
dsf.sort_values(["permno", "date"]).to_csv(OUT / "v1_dsf.csv", index=False)
delist.to_csv(OUT / "v1_delist.csv", index=False)
(OUT / "v1_pull.provenance.txt").write_text(
    f"Source: CRSP via WRDS (PostgreSQL), Python package wrds {version('wrds')}\n"
    f"Tables: crsp.stocknames, crsp.dsf, crsp.dsedelist\n"
    f"Window: {START} to {END}\n"
    f"Pulled: {date.today()}\n"
    f"PERMCOs: {len(frame)} from outputs/v1_sample_frame.csv (filters 1-3), plus SPY (PERMNO {SPY_PERMNO})\n"
    f"Rows: crsp.stocknames {len(names)}, crsp.dsf {len(dsf)}, crsp.dsedelist {len(delist)}\n")

print(f"Pulled {names['permco'].nunique()} PERMCOs, {dsf['permno'].nunique()} PERMNOs, "
      f"{len(dsf)} daily rows, {len(delist)} delisting rows into {OUT.relative_to(ROOT)}/")
missing = sorted(set(frame["permco"]) - set(names["permco"]))
print(f"PERMCOs with no CRSP name record in the window: {len(missing)}")
