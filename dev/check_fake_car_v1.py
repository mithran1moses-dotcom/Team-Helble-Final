"""
check_fake_car_v1.py: checks outputs/car_0_2_FAKE.csv (code/04b on the FAKE data
from dev/make_fake_crsp_v1.py) against answers worked out by hand.

Each fake return is alpha + beta * mkt exactly in 2022, so the market model
recovers alpha and beta, and the CAR is the sum of the abnormal returns put in:
    1  CAR = -0.05 - 0.10 + 0.02 = -0.13, 3 event days
    2  PERMNO 202 chosen (larger market value); CAR = 3 * -0.02 = -0.06
    3  day 0: -0.30; day +1 dropped (a quote); day +2: the delisting return -0.90
       minus the model's prediction 2 * mkt(Mar 13). CAR = -0.30 + (-0.90 - 2 * mkt(Mar 13)), 2 event days
    4  fails filter 5 (150 days in 2022)
    5  fails filter 4 (no trade on 2023-03-08)
    6  fails filter 4 (no common share)
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
car = pd.read_csv(ROOT / "outputs" / "car_0_2_FAKE.csv").set_index("permco")
k_mar13 = list(pd.bdate_range("2022-01-03", "2023-06-30")).index(pd.Timestamp("2023-03-13"))
mkt_mar13 = ((k_mar13 % 7) - 3) / 1000

assert abs(car.loc[1, "car_0_2"] - (-0.13)) < 1e-9 and car.loc[1, "n_event_days"] == 3
assert abs(car.loc[1, "beta"] - 1.5) < 1e-9 and abs(car.loc[1, "alpha"] - 0.001) < 1e-9
assert car.loc[2, "permno"] == 202 and car.loc[2, "n_common_classes"] == 2
assert abs(car.loc[2, "car_0_2"] - (-0.06)) < 1e-9
assert abs(car.loc[3, "car_0_2"] - (-0.30 + (-0.90 - 2 * mkt_mar13))) < 1e-9
assert car.loc[3, "n_event_days"] == 2 and "delisting" in car.loc[3, "note"]
assert not car.loc[4, "enough_est_days"] and car.loc[4, "n_est_days"] == 150 and pd.isna(car.loc[4, "car_0_2"])
assert not car.loc[5, "traded_on_mar8"] and pd.isna(car.loc[5, "car_0_2"])
assert not car.loc[6, "traded_on_mar8"] and pd.isna(car.loc[6, "car_0_2"])
print("All fake CRSP checks passed.")
