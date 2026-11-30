"""
build_link_check_v1.py: draws the random sample of v1 links for the hand check
(instructor audit B1: "a hand-checked sample of links").

    python dev/build_link_check_v1.py

A v1 link is one row of inputs/links/bank_link_v1.csv: a bank subsidiary, the
holding company that owns it, and that company's CRSP PERMCO (code/01d). The
v0 links were all hand-checked (audits/link_check_sheet.md), so the sample is
drawn only from v1-only links: rows whose holding company is in the main
regression and was not one of the 12 v0 companies. 20 rows, drawn with a fixed
seed, so anyone can redraw the same sample.

A person then checks each row on FFIEC NIC as of 12/31/2022 and records the
result in audits/link_check_v1.md.

Inputs : inputs/links/bank_link_v1.csv (code/01d), inputs/links/bank_link_v0.csv,
         outputs/analysis_sample.csv (code/05)
Output : audits/link_check_v1_sample.csv (the 20 rows, with lookup links)
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
N_CHECK = 20
SEED = 331

# 1. Every v1 link, with the ticker of its holding company from the analysis sample.
link = pd.read_csv(ROOT / "inputs" / "links" / "bank_link_v1.csv")
assert link["bank_rssd"].is_unique
sample = pd.read_csv(ROOT / "outputs" / "analysis_sample.csv",
                     usecols=["bhc_rssd", "ticker", "in_main_spec"])
assert sample["bhc_rssd"].is_unique
link = link.merge(sample, on="bhc_rssd", how="inner", validate="m:1")

# 2. The pool: links of holding companies in the main regression, leaving out
#    the 12 v0 companies, whose links were already hand-checked.
v0_holders = set(pd.read_csv(ROOT / "inputs" / "links" / "bank_link_v0.csv")["bhc_rssd"])
pool = link[link["in_main_spec"] & ~link["bhc_rssd"].isin(v0_holders)].sort_values("bank_rssd")

# 3. Draw 20 rows with a fixed seed, and add the pages a person opens to check them.
#    NIC shows ownership on any date; FDIC BankFind is the fallback for banks that
#    have since closed, where NIC's profile link can fail.
check = pool.sample(N_CHECK, random_state=SEED).sort_values(["ticker", "bank_rssd"])
check["nic_bank_url"] = "https://www.ffiec.gov/npw/Institution/Profile/" + check["bank_rssd"].astype(str)
check["nic_holder_url"] = "https://www.ffiec.gov/npw/Institution/Profile/" + check["bhc_rssd"].astype(str)
check["fdic_bank_url"] = ("https://banks.data.fdic.gov/bankfind-suite/bankfind/details/"
                          + check["fdic_cert"].astype(int).astype(str))
check = check[["ticker", "bhc_rssd", "bhc_name", "bank_rssd", "bank_name", "fdic_cert",
               "nic_bank_url", "nic_holder_url", "fdic_bank_url"]]

out = ROOT / "audits" / "link_check_v1_sample.csv"
check.to_csv(out, index=False)
print(f"Pool: {len(pool)} v1-only links of {pool['bhc_rssd'].nunique()} holding companies")
print(f"Wrote {out.relative_to(ROOT)}: {len(check)} rows, "
      f"{check['bhc_rssd'].nunique()} holding companies")
print(check[["ticker", "bhc_rssd", "bhc_name", "bank_rssd", "bank_name"]].to_string(index=False))
