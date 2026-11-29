"""
05c_today_screen.py

Builds the dashboard's "today" fragility screen for the v1 full sample: the latest
call-report measures (09/30/2026) for every holding company in the v1 sample that
still files, labeled with the ticker it traded under in March 2023.

Inputs : outputs/bhc_measures_2026Q3_v1.csv   (code/02 2026Q3 09302026 v1)
         outputs/analysis_sample.csv          (code/05: the v1 sample, with tickers)
Output : outputs/today_screen.csv             one row per holding company still filing

Caveat (README threats): banks are linked to holding companies as of 12/31/2022, so
subsidiaries added since are not captured, and companies that failed or merged
since 2023 (e.g. SIVB, SBNY, FRC, CMA) no longer appear.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
LATEST = "2026Q3"

# 1. Latest measures, and the v1 sample's tickers (one per holding company).
latest = pd.read_csv(OUT / f"bhc_measures_{LATEST}_v1.csv")
sample = pd.read_csv(OUT / "analysis_sample.csv")[["bhc_rssd", "ticker"]]
assert latest["bhc_rssd"].is_unique and sample["bhc_rssd"].is_unique

# 2. Keep the sample's holding companies that still file, with their ticker.
screen = latest.merge(sample, on="bhc_rssd", how="inner", validate="1:1")
screen.to_csv(OUT / "today_screen.csv", index=False)
gone = len(sample) - len(screen)
print(f"Wrote outputs/today_screen.csv: {len(screen)} of {len(sample)} sample holding companies "
      f"still file at {LATEST}; {gone} no longer do (failed, merged or delisted)")
