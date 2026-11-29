"""
make_fake_crsp_v1.py: writes tiny FAKE CRSP files in the shape code/03b saves, so
code/04b can be checked against hand-worked answers before the real WRDS pull.

    python dev/make_fake_crsp_v1.py
    python code/04b_event_study_v1.py FAKE
    python dev/check_fake_car_v1.py

Market (SPY, PERMNO 84398): on the k-th business day from 2022-01-03, mkt(k) = ((k % 7) - 3) / 1000.
Companies (PERMCO -> what it tests):
    1  clean: ret = 0.001 + 1.5 * mkt every day; abnormal -0.05, -0.10, +0.02 on days 0, +1, +2
    2  two common share classes: 202 (larger market value on 2023-03-08) must be chosen;
       202: ret = 1.0 * mkt, abnormal -0.02 each event day; 201 (smaller) has abnormal +0.50
    3  stops trading: ret = 2 * mkt; trade on day 0 (abnormal -0.30); day +1 is a quote
       (price < 0, dropped); no trade on day +2 but a delisting return of -0.90 dated that day
    4  only 150 trading days in 2022: fails filter 5, no CAR
    5  price < 0 on 2023-03-08 (no trade): fails filter 4, no CAR
    6  no common share on file: fails filter 4, no CAR
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "inputs" / "prices" / "crsp_FAKE"
OUT.mkdir(parents=True, exist_ok=True)

days = pd.bdate_range("2022-01-03", "2023-06-30")
mkt = pd.Series([((k % 7) - 3) / 1000 for k in range(len(days))], index=days)
event = pd.to_datetime(["2023-03-09", "2023-03-10", "2023-03-13"])


def series(permno, permco, alpha, beta, abnormal, prc=20.0, shrout=1000, drop=()):
    """Daily rows: ret = alpha + beta * mkt, plus an abnormal return on each event day."""
    rows = []
    for d in days:
        if d in drop:
            continue
        r = alpha + beta * mkt[d] + (abnormal[list(event).index(d)] if d in event else 0.0)
        rows.append({"permno": permno, "permco": permco, "date": d.date(), "ret": r, "retx": r,
                     "prc": prc, "shrout": shrout, "vol": 1000})
    return pd.DataFrame(rows)


spy = pd.DataFrame({"permno": 84398, "permco": 9999, "date": days.date, "ret": mkt.values,
                    "retx": mkt.values, "prc": 400.0, "shrout": 1e6, "vol": 1e6})
a = series(101, 1, 0.001, 1.5, [-0.05, -0.10, 0.02])
b_small = series(201, 2, 0.0, 1.0, [0.50, 0.50, 0.50], prc=10.0, shrout=100)
b_big = series(202, 2, 0.0, 1.0, [-0.02, -0.02, -0.02], prc=50.0, shrout=1000)
after_day1 = [d for d in days if d > pd.Timestamp("2023-03-10")]
c = series(301, 3, 0.0, 2.0, [-0.30, 0.0, 0.0], drop=after_day1)
c.loc[c["date"] == pd.Timestamp("2023-03-10").date(), "prc"] = -5.0  # a quote, not a trade
d = series(401, 4, 0.0, 1.0, [0, 0, 0], drop=[x for x in days if x.year == 2022][150:])
e = series(501, 5, 0.0, 1.0, [0, 0, 0])
e.loc[e["date"] == pd.Timestamp("2023-03-08").date(), "prc"] = -20.0
dsf = pd.concat([spy, a, b_small, b_big, c, d, e], ignore_index=True)
dsf.to_csv(OUT / "v1_dsf.csv", index=False)

names = pd.DataFrame({
    "permno": [84398, 101, 201, 202, 301, 401, 501],
    "permco": [9999, 1, 2, 2, 3, 4, 5],
    "ticker": ["SPY", "AAA", "BBS", "BBB", "CCC", "DDD", "EEE"],
    "comnam": ["SPDR", "A BANK", "B BANK CL B", "B BANK", "C BANK", "D BANK", "E BANK"],
    "shrcd": [73, 11, 11, 11, 11, 11, 11], "exchcd": [4, 1, 1, 1, 1, 1, 1],
    "namedt": "2000-01-01", "nameenddt": ["2024-12-31"] * 4 + ["2023-03-13", "2024-12-31", "2024-12-31"]})
names.to_csv(OUT / "v1_names.csv", index=False)
pd.DataFrame({"permno": [301], "dlstdt": ["2023-03-13"], "dlstcd": [584], "dlret": [-0.90],
              "dlretx": [-0.90], "dlprc": [0.0]}).to_csv(OUT / "v1_delist.csv", index=False)
pd.DataFrame({"bhc_rssd": [1001, 1002, 1003, 1004, 1005, 1006], "permco": [1, 2, 3, 4, 5, 6],
              "bhc_name": list("ABCDEF"), "total_assets": 2_000_000}).to_csv(OUT / "v1_sample_frame.csv", index=False)
print(f"Wrote fake CRSP files to {OUT.relative_to(ROOT)}/")
