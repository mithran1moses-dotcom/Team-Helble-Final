"""
01d_build_link_table_v1.py

Builds the v1 link table: one row per bank subsidiary of every listed bank
holding company in the v1 universe, as of 12/31/2022 (DECISIONS.md, "v1 full
sample", filters 1 and 2). Replaces the hand-entered v0 list with a fully
scripted one. Reports how many entities each step keeps.

Inputs : inputs/links/raw/crsp_20240930v2.csv          NY Fed CRSP-FRB link file (code/01a)
         inputs/links/raw/fdic_financials_20221231.csv  FDIC holders, 12/31/2022 (code/01c)
         outputs/bank_measures_2022Q4.csv               call report filers: RSSD <-> FDIC cert (code/02)
Outputs: inputs/links/bank_link_v1.csv                  one row per (holding company, bank)
         outputs/v1_universe_counts.csv                 entities kept at each step

Rules:
    - Universe: every NY Fed link valid on 2022-12-31 (entity RSSD -> CRSP PERMCO).
    - A bank belongs to an entity if the FDIC lists the entity as its holding
      company (RSSDHCR), or if the bank IS the entity (a listed bank with no
      holding company, like Zions).
    - Banks owned by another bank (PARCERT not 0) are left out: the parent
      bank's call report already includes them.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "inputs" / "links" / "raw"
AS_OF = 20221231

# 1. Universe: listed entities with a NY Fed link valid on 12/31/2022.
nyfed = pd.read_csv(RAW / "crsp_20240930v2.csv")
universe = nyfed[(nyfed["dt_start"] <= AS_OF) & (nyfed["dt_end"] >= AS_OF)]
universe = universe.rename(columns={"entity": "bhc_rssd", "name": "bhc_name"})[
    ["bhc_rssd", "permco", "bhc_name", "inst_type"]]
assert universe["bhc_rssd"].is_unique and universe["permco"].is_unique

# 2. FDIC-insured banks on 12/31/2022, with their call-report RSSD (joined on
#    the FDIC certificate number, which the call report's POR file carries).
fdic = pd.read_csv(RAW / "fdic_financials_20221231.csv")
fdic["RSSDHCR"] = pd.to_numeric(fdic["RSSDHCR"], errors="coerce").fillna(0).astype(int)
fdic["PARCERT"] = pd.to_numeric(fdic["PARCERT"], errors="coerce").fillna(0).astype(int)
filers = pd.read_csv(ROOT / "outputs" / "bank_measures_2022Q4.csv", usecols=["bank_rssd", "bank_name", "fdic_cert"])
filers = filers[filers["fdic_cert"] > 0]
assert filers["fdic_cert"].is_unique
banks = fdic.merge(filers, left_on="CERT", right_on="fdic_cert", how="inner", validate="1:1")

# 3. Leave out banks owned by another bank (already inside the parent's call report).
owned_by_bank = banks["PARCERT"] != 0
banks = banks[~owned_by_bank]

# 4. Link each bank to an entity: by its holding company, or because it is the entity.
by_holder = banks.merge(universe, left_on="RSSDHCR", right_on="bhc_rssd", how="inner", validate="m:1")
by_self = banks.merge(universe, left_on="bank_rssd", right_on="bhc_rssd", how="inner", validate="1:1")
link = pd.concat([by_holder, by_self], ignore_index=True)
assert link["bank_rssd"].is_unique, "a bank was linked to two entities"
link = link.rename(columns={"CERT": "fdic_cert_fdic"})[
    ["bhc_rssd", "permco", "bhc_name", "inst_type", "bank_rssd", "bank_name", "fdic_cert"]]
link["link_source"] = "NY Fed crsp_20240930v2 (valid 2022-12-31) + FDIC BankFind RSSDHCR, REPDTE 20221231"
link = link.sort_values(["bhc_rssd", "bank_rssd"]).reset_index(drop=True)
link.to_csv(ROOT / "inputs" / "links" / "bank_link_v1.csv", index=False)

# 5. Counts for the audit trail (README and specs_tried quote these).
counts = pd.DataFrame([
    {"step": "1. NY Fed link valid on 2022-12-31", "entities": len(universe)},
    {"step": "2. files a 12/31/2022 call report through at least one bank", "entities": link["bhc_rssd"].nunique()},
])
counts["dropped"] = counts["entities"].shift(1) - counts["entities"]
counts.to_csv(ROOT / "outputs" / "v1_universe_counts.csv", index=False)
print(counts.to_string(index=False))
print(f"Linked banks: {len(link)} (left out {int(owned_by_bank.sum())} banks owned by another bank)")
print("Wrote inputs/links/bank_link_v1.csv and outputs/v1_universe_counts.csv")
