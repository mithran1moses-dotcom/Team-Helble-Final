# Response to the instructor audit (Checkpoint 3)

Replies to `audits/05_instructor_audit.md` (audited commit `61ed6c7`; PR #10, checklist in issue #11). Each finding is marked **fixed** (with the commit), **disputed** (with the reason), or **open / disclosed** (where it is written down, and the plan).

Draft started 2026-11-23 by Lucas Koranda with Claude Code, on branch `v0-pipeline`. Riley (D in the v1 plan) owns this file and finishes it.

| ID | Finding | Status | Where |
|---|---|---|---|
| B1 | v1 is not on the full sample | **Fixed**: full sample run (300 banks in the main spec); 20 random v1 links hand-checked on NIC, 20 of 20 confirmed (`audits/link_check_v1.md`) | below |
| B2 | Live dashboard deploys from `main`; the work is not on `main` | **Fixed**: PR #9 merged (`3b615a2`), live app checked 11/29; PR #6 merged (`60fdeab`) | below |
| B3 | Call reports include resubmissions made after the event | **Fixed at v0**: flag and robustness row (`1bb2c48`); as-filed 10-K values and robustness row (`9bec056`); full-sample values open | below |
| B4 | The CAR hand check is still the auditor's | **Fixed**: KEY and BCML recomputed in Excel, match to all decimals shown; signed in `audits/car_hand_check.md` | below |
| CP2 A3 | Proposal hypothesis; "today" screen | **Fixed**: screen (`9932a41`); hypothesis (`23bb04c`, `da7732e`) | below |

## B1 · Fixed: v1 runs on the full sample

**What we did:**
1. **Filters written down first.** `DECISIONS.md` ("v1 full sample") and `specs_tried.md` #12 were committed on 2026-11-29 (`2c53c9c`), before any v1 data existed. No liquidity floor (a team decision, disclosed).
2. **Scripted universe.** NY Fed links valid on 2022-12-31 → bank subsidiaries from the FDIC's holding-company records (`code/01c`, `01d`). This replaces the hand-downloaded NIC files, and the script reproduces all 19 hand-checked v0 links exactly.
3. **CRSP for every company.** Pulled on 2026-11-29 with Lucas's WRDS login (`code/03b`; provenance in `inputs/prices/crsp/v1_pull.provenance.txt`). The event study (`code/04b`) is tested on fake CRSP data with hand-worked answers, and reproduces the 12 v0 CARs exactly (max difference 1e-16).
4. **Every exclusion counted** (`outputs/v1_universe_counts.csv`):

| Step | Holding companies |
|---|---|
| NY Fed link valid on 2022-12-31 | 343 |
| Files a 12/31/2022 call report | 327 |
| Total assets ≥ $1bn | 314 |
| Traded on 2023-03-08 | 308 |
| ≥ 200 trading days in 2022 (has a CAR) | 305 |
| Did not fail in the window (SIVB, SBNY out) | 303 |
| All three measures reported (main regression) | **300** |

**Result** (`specs_tried.md` #12, `outputs/regression_main.csv`, `regression_main_magnitudes.csv`):
- **Uninsured share:** −0.081 (p = 0.03), about −1.3 CAR points per SD.
- **Loss ratio:** −0.002 (p = 0.96).
- **Log assets:** −0.011 (p = 0.02). R² is 0.06.
- **Robustness rows #13–#16** give the same signs. That includes the 135 banks whose call reports were never resubmitted (−0.112, p = 0.08).

**Disclosed** (README threats list, `DECISIONS.md` clarifications):
- 38 savings-and-loan holding companies are in the universe, following filter 1 as written.
- 3 banks just over $1bn have no uninsured-deposit figure yet, and are counted out.
- A few unusual but reported values are kept (STT, SCHW, FRBK, AMP).

**Links hand-checked.** The scripted links reproduce the 19 hand-checked v0 links. For the v1-only links, `dev/build_link_check_v1.py` drew 20 at random (seed 331) from the 347 links of the 289 non-v0 holding companies in the main regression. Lucas Koranda checked each on FFIEC NIC as of 12/31/2022, a source the script never used, on 2026-11-30: **20 of 20 confirmed** (`audits/link_check_v1.md`). Later closures and one ticker change are noted there; none affects a 12/31/2022 link.

## B2 · Fixed: the work is on `main` and the live app shows it

- **Merged.** PR #9 was merged into `main` on 2026-11-23 (merge commit `3b615a2`). It contains every commit through `9cfda74`.
- **Live app checked.** On 2026-11-29, https://team-helble-final.streamlit.app/ was checked by hand. The Analysis tab reads "11 banks: BAC, CMA, FITB, JPM, KEY, PNC, TFC, USB, WAL, WFC, ZION. R² = 0.68", and its source caption says "failed banks excluded; HC3, t p-values". This matches `outputs/regression_main.csv`.
- **PR #6.** Updated on 2026-11-29 (commit `e0de345`) with the primary sources the CP2 audit asked for: FDIC FIL-37-2023 and Comerica's 8-K. The S&P and Weiss figures it had cited describe a *decline* in uninsured deposits, which conflicts with the FDIC letter and with our own 10-K check, so they are labeled unverified. Reviewed and signed by Lucas Koranda on 2026-11-29 (commit `5b27901`), then merged into `main` (merge commit `60fdeab`).
- **Magnitudes** (the CP3 check "coefficients only"). `code/06_regression.py` now writes `outputs/regression_main_magnitudes.csv`: the CAR change per one-standard-deviation change in each measure, with a 95% interval. The dashboard's Analysis tab shows it. At N = 11 the intervals are wide, about ±15 CAR points for both main measures.

## B3 · Fixed at v0: flag, robustness rows, and as-filed values from the 10-Ks

**What we changed (commit `1bb2c48`):**
- **The date, carried into the data.** `code/02` keeps each bank's "Last Date/Time Submission Updated On" from the POR file:
  - `last_updated` in `outputs/bank_measures_*.csv`;
  - `last_updated_max`, the latest date among a holding company's banks, in `outputs/bhc_measures_*.csv`.
  - Every bank must have a date (asserted).
- **The flag.** `code/05` adds `resubmitted_after_event` to `outputs/analysis_sample.csv`. It is True for 9 of 12 holding companies (asserted), matching `audits/amendments_check.md`. Only CMA, SIVB and WFC are False.
- **Tested on fake data.** The fake call reports now have last-updated dates, and `dev/check_fake_bhc_measures.py` checks `last_updated_max` against hand-worked answers.
- **The robustness row.** `code/06d_robustness_not_resubmitted.py` reruns the main spec on holding companies not resubmitted after Mar 9, 2023. It is logged as `specs_tried.md` #10 → `outputs/regression_not_resubmitted.*`. The rule was written in `DECISIONS.md` ("Resubmitted call reports") before the run.
- **Nothing else moved.** Every existing output column is unchanged (only new columns were added), and the regression CSVs are identical.

**Result at v0:** not estimable. After dropping SIVB (failed) and the 9 resubmitted banks, only CMA and WFC are left, fewer than the 4 coefficients. `outputs/regression_not_resubmitted.csv` says so instead of reporting a number. In v1, about 59% of filers with assets ≥ $1B were not resubmitted (`audits/amendments_check_summary.csv`), so the row will run. The README will then say whether the main coefficients move.

**Added (commit `9bec056`): an as-filed uninsured measure from the 10-Ks.**
- **Source.** Each holding company's 10-K for 2022, all filed Feb 14–28, 2023, before day 0. The values were collected by hand from SEC EDGAR, with the URL and wording for each, in `inputs/asfiled/uninsured_10k_2022q4.csv`; the method is in the README there.
- **Scope check.** A 10-K figure stands in for the original call report only when it uses call-report scope (U.S. offices, regulatory method). It passes for CMA and SIVB, which never resubmitted: they match their call reports to within $0.1bn. WFC, also never resubmitted but with consolidated scope, is 29% off. So JPM, BAC and USB (consolidated or firmwide figures) get no as-filed value.
- **What changed** (`code/05b_asfiled_uninsured.py` → `outputs/asfiled_uninsured_comparison.csv`). Since filing, uninsured deposits in the call report rose 27% for FITB and 13% for KEY. They moved less than 6% for PNC, TFC, WAL and ZION.
- **Robustness row** (`code/06e_robustness_asfiled_uninsured.py`, `specs_tried.md` #11 → `outputs/regression_asfiled_uninsured.csv`). This reruns the main spec with the as-filed share where available. The uninsured slope goes from −0.15 (p = 0.89) to −0.40 (p = 0.77); the loss-ratio and size slopes barely move. The README threats list says so.
- **Still open for v1:** the 10-K figures for the full sample, or a stated rule for banks without a same-scope figure. Whether the FR Y-9C has a usable uninsured-deposit item is not checked yet. Owner: Lucas.

## B4 · Fixed: our own CAR hand check, in Excel

- **Two banks.** KEY, and BCML (BayCom Corp, $2.5bn), a small bank drawn at random with a fixed seed from the 80 regression banks under $3bn with all three event days.
- **The spreadsheet.** `dev/build_car_hand_check.py` writes an Excel workbook with each bank's and SPY's CRSP daily returns. **Excel formulas** (SLOPE, INTERCEPT, SUM) compute the market model and the CAR, independently of our Python code. The workbook holds CRSP data, so it is git-ignored under the WRDS license.
- **Pre-check.** Recomputing those formulas on the workbook's rows gives exactly the pipeline's values: KEY −0.334754 and BCML −0.124127, each with 251 estimation days and 3 event days.
- **Checked in Excel.** On 2026-11-30 Lucas Koranda opened the workbook and read the formula cells. Excel gives KEY −0.334753623 and BCML −0.124127433, equal to `outputs/car_0_2_v1.csv` (difference 0 on both sheets), with 251 estimation days each. Alpha and beta also match. Signed in `audits/car_hand_check.md`.

## CP2 A3 · Fixed: the "today" screen and the hypothesis

How the CP2 audit said to show it: "The proposal has no placeholder, and the screen shows the latest report date." Both now hold on `main`.

- **Screen: fixed** (commit `9932a41`), confirmed in the CP3 audit. The fragility screen opens on "Today: latest call reports (09/30/2026)".
- **Hypothesis: fixed** (commits `23bb04c` and `da7732e`).
  - The plain-text placeholder "TEAM HYPOTHESIS AND THOUGHTS" is gone. `PROPOSAL.md` now has a `## Hypothesis` section.
  - It states the team's prediction: banks with more uninsured deposits and larger bond losses will not necessarily have worse returns.
  - It states the result that would count against it: in the full sample, uninsured share or the loss ratio being statistically significant and clearly negative. That maps directly onto the main regression.
  - The team's motivation paragraph is kept, under its own heading ("Why We Chose SVB"). Typos were fixed in PR #13.
- **Authorship.** The prediction is the team's own sentence (Mithran, commit `2601c58`). The sentence on what would count against it is Lucas's (commit `da7732e`).
- **Where it stands now.** At N = 11 the results lean the hypothesis's way: neither fragility slope is distinguishable from zero (`outputs/regression_main.csv`). The full-sample run (B1) is the real test.
