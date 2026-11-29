"""
02b_v1_sample_frame.py

Applies v1 filter 3 (total assets >= $1 billion at 12/31/2022; DECISIONS.md,
"v1 full sample") and writes the list of holding companies whose stock returns
code/03 pulls from CRSP. The CRSP-based filters (4: traded on 2023-03-08;
5: >= 200 trading days in 2022) come later, in code/04 and code/05.

Inputs : outputs/bhc_measures_2022Q4_v1.csv   (code/02 ... v1)
         outputs/v1_universe_counts.csv       (code/01d: filters 1-2)
Outputs: outputs/v1_sample_frame.csv          one row per holding company passing filters 1-3
         outputs/v1_universe_counts.csv       the filter 3 row added
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
MIN_ASSETS = 1_000_000  # $1 billion, in the call report's $ thousands

# 1. Filter 3: total assets >= $1bn, summed over each holding company's banks.
bhc = pd.read_csv(OUT / "bhc_measures_2022Q4_v1.csv")
assert bhc["bhc_rssd"].is_unique and bhc["permco"].is_unique
frame = bhc[bhc["total_assets"] >= MIN_ASSETS][["bhc_rssd", "permco", "bhc_name", "total_assets"]]
frame.to_csv(OUT / "v1_sample_frame.csv", index=False)

# 2. Add the filter 3 row to the running counts (keep only the filter 1-2 rows
#    written by code/01d, so rerunning this script does not add a duplicate row).
counts = pd.read_csv(OUT / "v1_universe_counts.csv")
counts = counts[counts["step"].str[:2].isin(["1.", "2."])]
counts = pd.concat([counts, pd.DataFrame([{"step": "3. total assets >= $1bn at 12/31/2022",
                                           "entities": len(frame)}])], ignore_index=True)
counts["dropped"] = counts["entities"].shift(1) - counts["entities"]
counts.to_csv(OUT / "v1_universe_counts.csv", index=False)
print(counts.to_string(index=False))
print(f"Wrote outputs/v1_sample_frame.csv ({len(frame)} holding companies for the CRSP pull)")
