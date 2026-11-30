# CAR hand check (instructor audit B4)

The instructor's audit asked us to recompute `car_0_2` for one bank ourselves, outside the pipeline, and record the inputs, the formula and both values, matching to 4 decimals. We check two banks:
- **KEY**, which the audit suggested;
- **BCML** (BayCom Corp, $2.5bn in assets), a small bank. It was drawn at random (seed 331, set in `dev/build_car_hand_check.py`) from the 80 banks in the main regression with total assets under $3bn, all three event days, and no delisting note.

## What the pipeline does (`code/04b_event_study_v1.py`)

1. Keep each stock's CRSP daily return (`ret`, which includes dividends) on days with a real trade (price > 0), and SPY's on the same days.
2. **Market model on 2022:** regress the bank's daily return on SPY's over every 2022 trading day. That gives alpha (intercept) and beta (slope).
3. **Abnormal return** on each event day = bank return − (alpha + beta × SPY return), on Mar 9, 10 and 13, 2023 (days 0, +1, +2).
4. **`car_0_2`** = the sum of the three abnormal returns.

## The spreadsheet

`dev/build_car_hand_check.py` writes `inputs/prices/crsp/car_hand_check.xlsx`, one sheet per bank. The file is **git-ignored**, because it holds raw CRSP data (WRDS license). To rebuild it you need the CRSP pull from `code/03b`.

Each sheet lists the bank's and SPY's daily CRSP returns: 251 rows for 2022, then the 3 event days. **Excel** does the calculation, not our Python code:

| Cell | Formula | Meaning |
|---|---|---|
| H2 | `=SLOPE(bank 2022 returns, SPY 2022 returns)` | beta |
| H3 | `=INTERCEPT(bank 2022 returns, SPY 2022 returns)` | alpha |
| H4 | `=COUNT(bank 2022 returns)` | estimation days (should be 251) |
| E (event rows) | `=bank return − ($H$3 + $H$2 × SPY return)` | abnormal return on each event day |
| H5 | `=SUM(the 3 abnormal returns)` | CAR from the spreadsheet |
| H6 | value from `outputs/car_0_2_v1.csv` | CAR from the pipeline |
| H7 | `=H5 − H6` | difference |

## Results

The pipeline values are from `outputs/car_0_2_v1.csv`. The spreadsheet values were read from cells H2, H3 and H5 of each sheet in Excel:

| Bank | Pipeline alpha | Pipeline beta | Pipeline `car_0_2` | Spreadsheet alpha (H3) | Spreadsheet beta (H2) | Spreadsheet CAR (H5) | Match to 4 decimals? |
|---|---|---|---|---|---|---|---|
| KEY | −0.000014 | 1.039499 | −0.334754 | −0.0000145 | 1.039499 | −0.334754 | Yes |
| BCML | 0.000507 | 0.424273 | −0.124127 | 0.000507 | 0.424273 | −0.124127 | Yes |

On both sheets H4 (estimation days) reads 251 and H7 (spreadsheet CAR − pipeline CAR) reads 0. Excel shows the CAR as −0.334753623 for KEY and −0.124127433 for BCML, the same as the pipeline to all 9 decimals shown.

**Checked by:** Lucas Koranda, 2026-11-30. I opened the workbook in Excel and read H2–H7 on the KEY and BCML sheets.

## Related evidence

- **A second data source.** The instructor's CP2 audit recomputed KEY's CAR from yfinance prices and got −0.3347 (ours: −0.3348). Yahoo's adjusted prices are a different source from CRSP, and the two agree to 4 decimals.
- **v0 vs. v1 code.** The full-sample event study (`code/04b`) reproduces the v0 event study's CARs (`code/04`) exactly for all 12 v0 banks (max difference 1e-16).
- **Fake data.** `code/04b` passes fake CRSP data with hand-worked answers (`dev/make_fake_crsp_v1.py`, `dev/check_fake_car_v1.py`).
