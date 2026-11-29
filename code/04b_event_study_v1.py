"""
04b_event_study_v1.py

Market-model event study for the v1 full sample. Same model as code/04 (v0):
    1. Fit  r_bank = alpha + beta * r_SPY  on daily returns in calendar 2022.
    2. Abnormal return on each event day = actual - (alpha + beta * r_SPY).
    3. car_0_2 = sum of abnormal returns on Mar 9, 10 and 13, 2023 (days 0, +1, +2).

It also picks each company's stock and records v1 filters 4 and 5
(DECISIONS.md, "v1 full sample"); code/05 applies them:
    - One PERMNO per company: the common share (code 10 or 11) whose name record
      covers 2023-03-08. If a company has two, keep the larger market value that day.
    - Filter 4, traded_on_mar8: a real trade on 2023-03-08 (price > 0).
    - Filter 5, enough_est_days: at least 200 days with a real trade in 2022.
      The CAR is computed only for companies passing both.

Days with no trade (CRSP price < 0, a bid/ask midpoint) are dropped, as in v0.
Delisting returns are compounded in on the delisting date, as in v0.

Usage:
    python code/04b_event_study_v1.py          # real CRSP pull (code/03b)
    python code/04b_event_study_v1.py FAKE     # fake data with hand-checked answers
                                               # (dev/make_fake_crsp_v1.py, dev/check_fake_car_v1.py)
Inputs : outputs/v1_sample_frame.csv, inputs/prices/crsp/v1_names.csv, v1_dsf.csv, v1_delist.csv
Output : outputs/car_0_2_v1.csv   one row per company in the frame (FAKE: car_0_2_FAKE.csv)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
FAKE = len(sys.argv) > 1 and sys.argv[1] == "FAKE"
CRSP = ROOT / "inputs" / "prices" / ("crsp_FAKE" if FAKE else "crsp")
FRAME = CRSP / "v1_sample_frame.csv" if FAKE else ROOT / "outputs" / "v1_sample_frame.csv"
OUTFILE = ROOT / "outputs" / ("car_0_2_FAKE.csv" if FAKE else "car_0_2_v1.csv")

SPY_PERMNO = 84398
DAY_BEFORE = pd.Timestamp("2023-03-08")                                   # filter 4
EVENT_DAYS = pd.to_datetime(["2023-03-09", "2023-03-10", "2023-03-13"])  # days 0, +1, +2
EST_START, EST_END = pd.Timestamp("2022-01-01"), pd.Timestamp("2022-12-31")
SAMPLE_END = pd.Timestamp("2023-06-30")
MIN_EST_DAYS = 200                                                       # filter 5

frame = pd.read_csv(FRAME)
names = pd.read_csv(CRSP / "v1_names.csv", parse_dates=["namedt", "nameenddt"])
daily = pd.read_csv(CRSP / "v1_dsf.csv", parse_dates=["date"])
delist = pd.read_csv(CRSP / "v1_delist.csv", parse_dates=["dlstdt"])
assert frame["permco"].is_unique and not daily.duplicated(["permno", "date"]).any()

# 1. One PERMNO per company: common shares whose name record covers 2023-03-08.
#    If there are several, keep the one with the larger market value that day
#    (|price| x shares outstanding).
on_day = names[names["shrcd"].isin([10, 11]) & (names["namedt"] <= DAY_BEFORE)
               & (names["nameenddt"] >= DAY_BEFORE) & names["permco"].isin(frame["permco"])]
on_day = on_day[["permco", "permno", "ticker"]].drop_duplicates("permno")
cap = daily[daily["date"] == DAY_BEFORE][["permno", "prc", "shrout"]]
on_day = on_day.merge(cap, on="permno", how="left", validate="1:1")
on_day["mktcap"] = on_day["prc"].abs() * on_day["shrout"]
on_day = on_day.sort_values(["permco", "mktcap"], ascending=[True, False], na_position="last")
pick = on_day.drop_duplicates("permco")[["permco", "permno", "ticker", "prc"]].copy()
pick["n_common_classes"] = pick["permco"].map(on_day.groupby("permco")["permno"].count())

# 2. Filter 4: a real trade on 2023-03-08 (price > 0, not a quote).
pick["traded_on_mar8"] = pick["prc"] > 0

# 3. Returns on trade days only, plus delisting returns, as in code/04.
no_trade = daily["prc"] <= 0
print(f"Dropping {int(no_trade.sum())} no-trade day(s) (price <= 0).")
rets = daily[~no_trade][["permno", "date", "ret"]]
dl = delist.dropna(subset=["dlret"]).rename(columns={"dlstdt": "date"})
dl = dl[dl["date"] <= SAMPLE_END][["permno", "date", "dlret"]]
assert dl["permno"].is_unique
rets = rets.merge(dl, on=["permno", "date"], how="outer", validate="1:1")
both = rets["ret"].notna() & rets["dlret"].notna()
rets["ret"] = np.where(both, (1 + rets["ret"]) * (1 + rets["dlret"]) - 1, rets["ret"].fillna(rets["dlret"]))
rets["has_dlret"] = rets["dlret"].notna()
rets = rets.dropna(subset=["ret"])

# 4. The market: SPY's return on the same day.
market = rets[rets["permno"] == SPY_PERMNO][["date", "ret"]].rename(columns={"ret": "mkt_ret"})
assert set(EVENT_DAYS) <= set(market["date"]), "an event day is missing from SPY"
banks = rets[rets["permno"] != SPY_PERMNO].merge(market, on="date", how="inner", validate="m:1")

# 5. For each company in the frame: filters 4-5, then the market model and CAR.
rows = []
for f in frame.itertuples():
    row = {"permco": f.permco, "bhc_rssd": f.bhc_rssd, "source": "FAKE" if FAKE else "CRSP"}
    chosen = pick[pick["permco"] == f.permco]
    if chosen.empty:  # no common share listed on 2023-03-08
        rows.append(row | {"traded_on_mar8": False, "enough_est_days": False,
                           "note": "no common share listed on 2023-03-08"})
        continue
    c = chosen.iloc[0]
    bank = banks[banks["permno"] == c.permno]
    est = bank[(bank["date"] >= EST_START) & (bank["date"] <= EST_END)]
    row |= {"permno": int(c.permno), "ticker": c.ticker, "n_common_classes": int(c.n_common_classes),
            "traded_on_mar8": bool(c.traded_on_mar8), "n_est_days": len(est),
            "enough_est_days": len(est) >= MIN_EST_DAYS}
    if not (row["traded_on_mar8"] and row["enough_est_days"]):
        rows.append(row | {"note": "fails filter 4 or 5; no CAR"})
        continue

    fit = sm.OLS(est["ret"], sm.add_constant(est["mkt_ret"])).fit()
    alpha, beta = fit.params["const"], fit.params["mkt_ret"]
    event = bank[bank["date"].isin(EVENT_DAYS)]
    abnormal = event["ret"] - (alpha + beta * event["mkt_ret"])

    # Say plainly when a CAR covers fewer than 3 days or includes a delisting return.
    notes = []
    if len(event) < 3:
        days = ", ".join(f"day {EVENT_DAYS.get_loc(d)}" for d in event["date"])
        notes.append(f"returns on {len(event)} of 3 event days ({days}); stopped trading")
    if event["has_dlret"].any():
        notes.append("includes CRSP delisting return")
    rows.append(row | {"alpha": alpha, "beta": beta, "n_event_days": len(event),
                       "car_0_2": abnormal.sum(), "note": "; ".join(notes)})

car = pd.DataFrame(rows)
assert car["permco"].is_unique and len(car) == len(frame)
has_car = car["traded_on_mar8"] & car["enough_est_days"]
assert car.loc[has_car, "car_0_2"].notna().all()
car.to_csv(OUTFILE, index=False)
print(f"Wrote {OUTFILE.relative_to(ROOT)}: {len(car)} companies, {int(has_car.sum())} with a CAR")
print(f"  fail filter 4 (no trade on 2023-03-08): {int((~car['traded_on_mar8']).sum())}")
print(f"  fail filter 5 (< {MIN_EST_DAYS} trade days in 2022), of those passing 4: "
      f"{int((car['traded_on_mar8'] & ~car['enough_est_days']).sum())}")
