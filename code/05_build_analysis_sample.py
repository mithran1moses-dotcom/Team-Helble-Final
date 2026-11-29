"""
05_build_analysis_sample.py

Builds the v1 full-sample analysis file: one row per listed bank holding company
with a CAR (DECISIONS.md, "v1 full sample"). Merges:
    sample frame    (filters 1-3: NY Fed link, call report, assets >= $1bn)  outputs/v1_sample_frame.csv
    measures        (12/31/2022 call report ratios)                           outputs/bhc_measures_2022Q4_v1.csv
    event-study CAR (filters 4-5 and car_0_2, Mar 9-13, 2023)                 outputs/car_0_2_v1.csv
and records how many holding companies each remaining step keeps.

Outputs: outputs/analysis_sample.csv     one row per holding company with a CAR (unique bhc_rssd), flags:
             failed_in_window          failed during Mar 9-13, 2023 (SIVB, SBNY): out of the main spec
             has_main_measures         uninsured share, loss ratio and size all present
             in_main_spec              not failed and has_main_measures: the main regression sample
             resubmitted_after_event   12/31/2022 call report resubmitted after Mar 9, 2023
         outputs/v1_universe_counts.csv  filter 4-6 rows and the main-measure row added

The v0 12-bank version of this file is in git history (commit 860cdd5 and
earlier); its results are logged in specs_tried.md #3-#11.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FAILED_IN_WINDOW = ["SIVB", "SBNY"]       # SIVB seized Mar 10, SBNY closed Mar 12, 2023
EVENT_DAY = pd.Timestamp("2023-03-09")    # day 0

# 1. The sample frame (filters 1-3) with its call report measures, one row per holding company.
frame = pd.read_csv(OUT / "v1_sample_frame.csv")
measures = pd.read_csv(OUT / "bhc_measures_2022Q4_v1.csv").drop(columns=["bhc_name", "total_assets", "permco"])
sample = frame.merge(measures, on="bhc_rssd", how="left", validate="1:1")
assert sample["bhc_rssd"].is_unique and sample["n_banks"].notna().all()

# 2. Add the event study, which has one row for every company in the frame.
car = pd.read_csv(OUT / "car_0_2_v1.csv").drop(columns=["permco"])
car = car.rename(columns={"note": "car_note", "source": "return_source"})
sample = sample.merge(car, on="bhc_rssd", how="left", validate="1:1")
assert sample["traded_on_mar8"].notna().all(), "a company in the frame has no event-study row"

# 3. Filters 4 and 5 (from code/04b): keep companies with a CAR.
n_frame = len(sample)
after_4 = sample[sample["traded_on_mar8"]]
sample = after_4[after_4["enough_est_days"]].copy()
assert sample["car_0_2"].notna().all() and sample["ticker"].is_unique

# 4. Size control: log of total assets ($ thousands as reported).
sample["log_total_assets"] = np.log(sample["total_assets"])

# 5. Flags. Failed in the event window: their collapse is the shock, not a reaction
#    to it (instructor audit A1). Main measures present: a few banks just over $1bn
#    do not yet report uninsured deposits (the reporting cutoff uses the prior year's
#    assets), so they cannot enter the regression. Resubmitted: instructor audit B3.
sample["failed_in_window"] = sample["ticker"].isin(FAILED_IN_WINDOW)
assert sorted(sample.loc[sample["failed_in_window"], "ticker"]) == sorted(FAILED_IN_WINDOW)
sample["has_main_measures"] = sample[["uninsured_dep_share", "unreal_loss_to_adj_equity", "log_total_assets"]].notna().all(axis=1)
sample["in_main_spec"] = ~sample["failed_in_window"] & sample["has_main_measures"]
sample["resubmitted_after_event"] = pd.to_datetime(sample["last_updated_max"]) > EVENT_DAY

# 6. Counts for the audit trail: keep the filter 1-3 rows from code/01d and 02b, add the rest.
counts = pd.read_csv(OUT / "v1_universe_counts.csv")
counts = counts[counts["step"].str[:2].isin(["1.", "2.", "3."])]
assert counts["entities"].iloc[-1] == n_frame
new_rows = [
    ("4. common stock traded on 2023-03-08", len(after_4)),
    ("5. at least 200 trading days in 2022 (has a CAR)", len(sample)),
    ("6. did not fail in the event window (SIVB, SBNY out)", int((~sample["failed_in_window"]).sum())),
    ("7. uninsured share, loss ratio and size all reported (main regression sample)", int(sample["in_main_spec"].sum())),
]
counts = pd.concat([counts, pd.DataFrame(new_rows, columns=["step", "entities"])], ignore_index=True)
counts["dropped"] = counts["entities"].shift(1) - counts["entities"]
counts.to_csv(OUT / "v1_universe_counts.csv", index=False)

# 7. Save, one row per holding company with a CAR.
sample = sample.sort_values("ticker").reset_index(drop=True)
sample.to_csv(OUT / "analysis_sample.csv", index=False)
print(counts.to_string(index=False))
print(f"Wrote outputs/analysis_sample.csv: {len(sample)} holding companies with a CAR; "
      f"{int(sample['in_main_spec'].sum())} in the main regression")
print("Left out for a missing main measure:",
      sample.loc[~sample["has_main_measures"], "ticker"].tolist())
