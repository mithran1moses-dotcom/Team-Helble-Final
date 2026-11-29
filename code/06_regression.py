"""
06_regression.py

Main regression on the v1 full sample, and the headline scatter.

    car_0_2 = a + b1*uninsured_dep_share + b2*unreal_loss_to_adj_equity + b3*log_total_assets + e
    with HC3 heteroskedasticity-robust standard errors and t-based p-values.

Main sample: in_main_spec in outputs/analysis_sample.csv, i.e. every holding
company that passed the v1 filters (DECISIONS.md, "v1 full sample"), did not fail
inside the event window (SIVB, SBNY: their collapse is the shock itself;
instructor audit A1) and reports all three measures. The with-failed-banks
version is the robustness run in code/06c_robustness_with_failed.py.

Why HC3 with t p-values (instructor audit A2): kept from v0, where small N made
HC1 with normal p-values overstate significance; at ~300 banks the two barely differ.

Input : outputs/analysis_sample.csv  (code/05_build_analysis_sample.py)
Output: outputs/regression_main.csv              coefficients, robust SEs, t p-values, N
        outputs/regression_main.txt              full statsmodels summary
        outputs/regression_main_magnitudes.csv   effect of a 1 SD change in each measure, in CAR points
        outputs/figures/scatter_loss_vs_car.png  unreal_loss_to_adj_equity vs car_0_2

Every spec run must be logged in specs_tried.md (this is #12).
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw to a file, no window
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
sample = pd.read_csv(OUT / "analysis_sample.csv")

# 1. Main sample: the in_main_spec banks from code/05. Its size must equal the
#    last row of the filter counts, so no bank drops out silently.
formula = "car_0_2 ~ uninsured_dep_share + unreal_loss_to_adj_equity + log_total_assets"
failed = sample[sample["failed_in_window"]]
assert sorted(failed["ticker"]) == ["SBNY", "SIVB"], failed["ticker"].tolist()
used = sample[sample["in_main_spec"]]
expected_n = int(pd.read_csv(OUT / "v1_universe_counts.csv")["entities"].iloc[-1])
assert len(used) == expected_n, f"{len(used)} banks in the main spec, counts say {expected_n}"

# 2. OLS with HC3 robust errors; use_t=True gives t-statistics and t p-values.
fit = smf.ols(formula, data=used).fit(cov_type="HC3", use_t=True)
assert int(fit.nobs) == expected_n

# 3. Save a tidy coefficient table and the full summary (both feed the dashboard and report).
table = pd.DataFrame({"term": fit.params.index, "coef": fit.params.values,
                      "robust_se": fit.bse.values, "t_stat": fit.tvalues.values,
                      "p_value": fit.pvalues.values})
table["cov_type"] = "HC3, t p-values"
table["n_obs"] = int(fit.nobs)
table["r_squared"] = fit.rsquared
table["banks_used"] = ", ".join(used["ticker"])
table.to_csv(OUT / "regression_main.csv", index=False)
(OUT / "regression_main.txt").write_text(str(fit.summary()))

# 3b. Magnitudes (checklist item 7): how many CAR points a one-standard-deviation
#     change in each measure goes with, holding the others fixed. SD is taken
#     across the banks in the regression. The 95% interval uses the same HC3 t interval.
ci = fit.conf_int(alpha=0.05)
regressors = ["uninsured_dep_share", "unreal_loss_to_adj_equity", "log_total_assets"]
magnitudes = pd.DataFrame({"term": regressors,
                           "sd_in_sample": [used[x].std() for x in regressors],
                           "coef": [fit.params[x] for x in regressors]})
magnitudes["car_change_per_1sd"] = magnitudes["coef"] * magnitudes["sd_in_sample"]
magnitudes["ci95_low_per_1sd"] = [ci.loc[x, 0] * sd for x, sd in zip(regressors, magnitudes["sd_in_sample"])]
magnitudes["ci95_high_per_1sd"] = [ci.loc[x, 1] * sd for x, sd in zip(regressors, magnitudes["sd_in_sample"])]
magnitudes["mean_car_0_2"] = used["car_0_2"].mean()
magnitudes["n_obs"] = int(fit.nobs)
magnitudes.to_csv(OUT / "regression_main_magnitudes.csv", index=False)

# 4. Scatter: x = main loss ratio, y = CAR. Dot area grows with the uninsured
#    deposit share. The banks in the main regression are solid blue; failed banks
#    (SIVB, SBNY) are hollow gray, shown for context but not in the regression.
#    With ~300 dots, only the failed banks and the five largest drops are labeled.
BLUE, INK, MUTED, SURFACE = "#2a78d6", "#0b0b0b", "#52514e", "#fcfcfb"
fig, ax = plt.subplots(figsize=(7, 4.5), facecolor=SURFACE)
ax.set_facecolor(SURFACE)
ax.scatter(used["unreal_loss_to_adj_equity"], used["car_0_2"],
           s=used["uninsured_dep_share"] * 60, color=BLUE, alpha=0.55,
           edgecolor=SURFACE, linewidth=0.5, zorder=3)
ax.scatter(failed["unreal_loss_to_adj_equity"], failed["car_0_2"],
           s=failed["uninsured_dep_share"] * 60, facecolor="none",
           edgecolor=MUTED, linewidth=1.5, zorder=3)
for row in used.nsmallest(5, "car_0_2").itertuples():
    ax.annotate(row.ticker, (row.unreal_loss_to_adj_equity, row.car_0_2),
                xytext=(7, 4), textcoords="offset points", fontsize=9, color=INK)
for row in failed.itertuples():
    ax.annotate(f"{row.ticker} (failed)", (row.unreal_loss_to_adj_equity, row.car_0_2),
                xytext=(7, -10), textcoords="offset points", fontsize=9, color=MUTED)

# Recessive axes and grid, plus a zero line for "no abnormal return".
ax.axhline(0, color=MUTED, linewidth=0.8, zorder=1)
ax.grid(color="#e4e3df", linewidth=0.6, zorder=0)
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
for side in ["left", "bottom"]:
    ax.spines[side].set_color(MUTED)
ax.tick_params(colors=MUTED, labelsize=9)
ax.set_xlabel("Unrealized securities losses / adjusted equity (12/31/2022)", color=INK, fontsize=10)
ax.set_ylabel("CAR, Mar 9–13, 2023 (days 0 to +2)", color=INK, fontsize=10)

ax.set_title(f"Securities losses vs. stock reaction to SVB's failure ({len(used)} banks + {len(failed)} failed)",
             color=INK, fontsize=11, loc="left")
fig.text(0.01, 0.01, "Dot size = uninsured deposit share. Hollow = failed in the window, not in the regression;\n"
         "SIVB's CAR covers day 0 only, SBNY's days 0 and +1 (both stopped trading).\n"
         "Returns: CRSP via WRDS. Source: outputs/analysis_sample.csv", color=MUTED, fontsize=8)
fig.tight_layout(rect=(0, 0.1, 1, 1))
# Make the figures folder if it is missing (e.g. a rebuild from an empty outputs/).
(OUT / "figures").mkdir(parents=True, exist_ok=True)
fig.savefig(OUT / "figures" / "scatter_loss_vs_car.png", dpi=200)

print(f"Regression on {int(fit.nobs)} banks, failed banks excluded (HC3 robust SEs, t p-values):")
print(table[["term", "coef", "robust_se", "t_stat", "p_value"]].round(4).to_string(index=False))
print(f"R-squared: {fit.rsquared:.3f}")
print("Per 1 SD of each measure (CAR points, 95% CI):")
print(magnitudes[["term", "sd_in_sample", "car_change_per_1sd", "ci95_low_per_1sd", "ci95_high_per_1sd"]].round(4).to_string(index=False))
print("Wrote outputs/regression_main.csv, regression_main.txt, regression_main_magnitudes.csv, figures/scatter_loss_vs_car.png")
