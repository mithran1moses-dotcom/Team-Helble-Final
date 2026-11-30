"""
build_car_hand_check.py: builds the spreadsheet for the CAR hand check (instructor audit B4).

    python dev/build_car_hand_check.py

Writes inputs/prices/crsp/car_hand_check.xlsx, one sheet per bank, holding that bank's
CRSP daily returns and SPY's. The CAR is computed by Excel formulas, not by Python:
    beta  = SLOPE(bank returns, SPY returns)       over the 2022 estimation days
    alpha = INTERCEPT(bank returns, SPY returns)   over the same days
    AR    = bank return - (alpha + beta * SPY return)   on Mar 9, 10 and 13, 2023
    CAR   = sum of the three ARs
A person opens the file in Excel, reads the CAR cell, and compares it with the
pipeline's value (outputs/car_0_2_v1.csv, from code/04b) in audits/car_hand_check.md.

Banks checked:
    KEY   suggested by the instructor's audit (B4), a large regional bank
    one small bank, drawn at random (seed 331) from the banks in the main regression
          with total assets under $3bn, all 3 event days and no delisting note

The workbook holds CRSP data, so it is saved under inputs/prices/crsp/, which is
git-ignored (WRDS license). Only the audit note with the results is committed.

Inputs : inputs/prices/crsp/v1_dsf.csv (code/03b), outputs/analysis_sample.csv (code/05)
Output : inputs/prices/crsp/car_hand_check.xlsx
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CRSP = ROOT / "inputs" / "prices" / "crsp"
OUTFILE = CRSP / "car_hand_check.xlsx"
SPY_PERMNO = 84398
EVENT_DAYS = pd.to_datetime(["2023-03-09", "2023-03-10", "2023-03-13"])

# 1. The two banks: KEY, and one small bank drawn at random with a fixed seed.
sample = pd.read_csv(ROOT / "outputs" / "analysis_sample.csv")
pool = sample[sample["in_main_spec"] & (sample["total_assets"] < 3_000_000)
              & (sample["n_event_days"] == 3) & sample["car_note"].isna()].sort_values("ticker")
small = pool.sample(1, random_state=331)["ticker"].iloc[0]
banks = sample.set_index("ticker").loc[["KEY", small]]

# 2. CRSP daily returns on days with a real trade (price > 0), as in code/04b.
daily = pd.read_csv(CRSP / "v1_dsf.csv", parse_dates=["date"])
daily = daily[daily["prc"] > 0][["permno", "date", "ret"]].dropna()
spy = daily[daily["permno"] == SPY_PERMNO][["date", "ret"]].rename(columns={"ret": "spy_ret"})

with pd.ExcelWriter(OUTFILE, engine="xlsxwriter") as xl:
    book = xl.book
    bold = book.add_format({"bold": True})
    for ticker, b in banks.iterrows():
        # 3. Rows: the 2022 estimation days, then the three event days. Only days
        #    where both the bank and SPY traded, as in the pipeline.
        r = daily[daily["permno"] == int(b["permno"])][["date", "ret"]].merge(spy, on="date", how="inner")
        est = r[r["date"].dt.year == 2022]
        event = r[r["date"].isin(EVENT_DAYS)]
        assert len(est) == int(b["n_est_days"]) and len(event) == 3, ticker
        rows = pd.concat([est, event], ignore_index=True)
        rows["window"] = ["estimation (2022)"] * len(est) + ["event day 0", "event day +1", "event day +2"]
        rows["date"] = rows["date"].dt.strftime("%Y-%m-%d")
        rows = rows.rename(columns={"ret": f"{ticker} return (CRSP ret)", "spy_ret": "SPY return (CRSP ret)"})
        rows.to_excel(xl, sheet_name=ticker, index=False, startrow=0)
        sheet = xl.sheets[ticker]

        # 4. Excel formulas. Data rows start on Excel row 2; columns B = bank, C = SPY.
        first, last_est = 2, 1 + len(est)
        ev = [last_est + 1, last_est + 2, last_est + 3]
        sheet.write(0, 4, "abnormal return", bold)
        for row in ev:
            sheet.write_formula(row - 1, 4, f"=B{row}-($H$3+$H$2*C{row})")
        labels = [
            ("beta = SLOPE(bank, SPY) over 2022", f"=SLOPE(B{first}:B{last_est},C{first}:C{last_est})"),
            ("alpha = INTERCEPT(bank, SPY) over 2022", f"=INTERCEPT(B{first}:B{last_est},C{first}:C{last_est})"),
            ("estimation days", f"=COUNT(B{first}:B{last_est})"),
            ("CAR = sum of the 3 abnormal returns", f"=SUM(E{ev[0]}:E{ev[2]})"),
            ("pipeline car_0_2 (outputs/car_0_2_v1.csv)", float(b["car_0_2"])),
            ("difference (CAR - pipeline)", "=H5-H6"),
        ]
        for i, (label, value) in enumerate(labels, start=1):
            sheet.write(i, 6, label, bold)
            if isinstance(value, str):
                sheet.write_formula(i, 7, value)
            else:
                sheet.write_number(i, 7, value)
        sheet.set_column(0, 0, 12)
        sheet.set_column(1, 3, 22)
        sheet.set_column(4, 4, 16)
        sheet.set_column(6, 6, 40)
        sheet.set_column(7, 7, 14)

print(f"Wrote {OUTFILE.relative_to(ROOT)}: sheets KEY and {small} (git-ignored: holds CRSP data)")
