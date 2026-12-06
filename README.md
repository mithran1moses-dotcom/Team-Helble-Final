# Bank Fragility: SVB, and Who's Next

**Team Helble** · Final project (Seed 6)

> **Dashboard, fast version (use this one):** https://team-helble-fast.streamlit.app/ · entry point `dashboard/app.py`, which runs the root `app.py`, so both versions show the same dashboard · installs only `dashboard/requirements.txt` (pandas and streamlit), so it starts in seconds
>
> **Dashboard, reproducible version (slower to start):** https://team-helble-final.streamlit.app/ · entry point `app.py` · installs the full root `requirements.txt`, every package pinned to the exact version we tested, so it can take a few minutes to start after the app sleeps or redeploys
>
> Both read only `outputs/` and deploy from this repo's `main` branch, so they update after each merge. Run locally with `streamlit run app.py`.

## Question

When Silicon Valley Bank failed (March 10, 2023), did listed banks with more **uninsured deposits** and larger **unrealized securities losses** suffer worse stock returns? Using the same measures, which listed banks look most fragile **today**?

**Who'd pay:** bank regulators (supervisory screening) and bank investors (risk screening).
**Benchmark paper:** Jiang, Matvos, Piskorski & Seru (2023), *Monetary Tightening and U.S. Bank Fragility in 2023: Mark-to-Market Losses and Uninsured Depositor Runs?*

## The final dataset (read backwards)

_Team decisions are logged in [`DECISIONS.md`](DECISIONS.md), which overrides this README wherever they conflict._

**Unit of observation:** one listed bank holding company (BHC) for one event. Call reports are filed by the bank subsidiaries, so we **sum each BHC's subsidiaries' dollar amounts first, then compute ratios**.
**Key:** `bhc_rssd` (the BHC's Federal Reserve ID), which must be unique (`assert`). Subsidiary-level files use `bank_rssd`.
**Sample (v1, full):** every listed bank holding company that passes filters fixed in advance (`DECISIONS.md`, "v1 full sample"): **343 → 327 → 314 → 308 → 305 with a CAR → 300 in the main regression** (`outputs/v1_universe_counts.csv`). "Holding company" includes 38 savings-and-loan holding companies and a few listed banks with no holding company. The 12-bank v0 sample (JPM, BAC, WFC, USB, PNC, TFC, FITB, KEY, ZION, WAL, CMA, SIVB) is in git history; its results are `specs_tried.md` #3–#11.

| bhc_rssd | ticker | bhc_name | report_period | total_assets | total_equity | uninsured_dep_share | htm_loss | afs_loss | unreal_loss_to_adj_equity | htm_loss_to_equity | car_0_2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 276579 | ZION | ZIONS BANCORPORATION, NATIONAL ASSOCIATION | 12312022 | 89,544,919 | 4,893,499 | 0.498 | −113,126 | 1,623,190 | 0.232 | −0.023 | −0.358 |

_(Real row from `outputs/analysis_sample.csv`, rebuilt 2026-11-29 for the full sample; ZION's values are unchanged from v0. Dollar amounts in $ thousands. ZION's HTM loss is negative: see the AFS-to-HTM transfer item in `audits/01_self_audit.md`.)_

| Variable | Definition | Source |
|---|---|---|
| `uninsured_dep_share` | RCON5597 / RCON2200 (summed over the BHC's subsidiaries) | Call report RC-O Memo 2, RC |
| `htm_loss`, `afs_loss` | Amortized cost minus fair value (positive = loss): HTM = 1754 − 1771, AFS = 1772 − 1773 | RC-B |
| `unreal_loss_to_adj_equity` | **Main measure.** (HTM loss + AFS loss) / (total equity + AFS loss). AFS losses are added back to the denominator because they are already deducted from book equity (3210). Follows Jiang, Matvos, Piskorski & Seru (2023). | RC-B, RC |
| `htm_loss_to_equity` | **Robustness.** HTM loss / total equity (3210) | RC-B, RC |
| `car_0_2` | Cumulative abnormal return over trading days 0 to +2 (Mar 9, 10 and 13, 2023), where day 0 = Mar 9, 2023. Market model vs. SPY, estimation window ending before 2023. SIVB: day 0 only. | CRSP daily stock file via WRDS (`ret`, includes dividends; delisting returns where they apply) |

**Why days 0 to +2:** the window covers SVB's stock crash (Mar 9), its seizure (Mar 10), and the Signature Bank closure and federal backstop (announced Sunday Mar 12, first traded Mar 13). It stops before the Credit Suisse shock on Mar 15. A longer window (e.g. 0 to +4) can be a robustness check, logged in `specs_tried.md`.

**Timing rule:** bank characteristics come from the **12/31/2022** call report, the last one filed before the event. **Caveat:** we use the current version of that report, and for 9 of our 12 holding companies the main bank resubmitted it after Mar 9, 2023 (`audits/amendments_check.md`), so some values may differ from what the market saw.

**Main regression** (`specs_tried.md` #12):
`car_0_2_i = a + b1·uninsured_dep_share + b2·unreal_loss_to_adj_equity + b3·log(total_assets) [+ b4·interaction] + e`, with HC3 robust standard errors and t-based p-values. Banks that failed inside the event window (SIVB in v0) are left out of the main spec and reported in a robustness run.

**Result (300 banks, `outputs/regression_main.csv`):** more uninsured deposits go with a bigger drop: −0.081 (p = 0.03), about −1.3 CAR points per SD (`outputs/regression_main_magnitudes.csv`). The loss ratio has no effect: −0.002 (p = 0.96). Larger banks fell slightly more: −0.011 (p = 0.02). R² is 0.06. Robustness rows #13–#16 give the same signs, including the run on banks whose call reports were never resubmitted.

**Chart:** `outputs/figures/scatter_loss_vs_car.png`, a scatter of `unreal_loss_to_adj_equity` (x) against `car_0_2` (y), with dot size showing `uninsured_dep_share`.

## Repo layout

```
DECISIONS.md                team decisions (source of truth)
CLAUDE.md                   instructions for coding agents
STATUS.md                   where the project stands
PROPOSAL.md                 project proposal (HW8); images in images/
specs_tried.md              log of every regression spec run
run_all.py                  rebuilds every output in order (python run_all.py)
code/                       numbered pipeline steps (run in order)
  00_download_call_reports.py FFIEC call reports for one quarter → inputs/call_reports/<quarter>/ (git-ignored)
  01a_download_nyfed_link.py  NY Fed CRSP-FRB link file → inputs/links/raw/
  01b_build_link_table.py     v0 only: 12 hand-named tickers → bank subsidiaries (inputs/links/bank_link_v0.csv, hand-checked)
  01c_download_fdic_holders.py  FDIC holding company of every insured bank, 12/31/2022 → inputs/links/raw/
  01d_build_link_table_v1.py  v1 universe: NY Fed links + FDIC holders → inputs/links/bank_link_v1.csv (filters 1-2)
  02_build_bank_measures.py   call report bulk files → outputs/bank_measures_*.csv (per bank), outputs/bhc_measures_*.csv (per holding company; _v1 = full sample)
  02b_v1_sample_frame.py      filter 3 (assets ≥ $1bn) → outputs/v1_sample_frame.csv
  03_download_crsp.py, 04_event_study.py   v0 only (12 banks) → outputs/car_0_2.csv
  03b_download_crsp_v1.py     CRSP daily data via WRDS for the v1 frame + SPY → inputs/prices/crsp/v1_* (git-ignored; needs WRDS login)
  04b_event_study_v1.py       filters 4-5 and the market-model CAR → outputs/car_0_2_v1.csv
  05_build_analysis_sample.py frame + measures + CARs → outputs/analysis_sample.csv, flags and filter counts
  05c_today_screen.py         latest call reports for the sample's banks still filing → outputs/today_screen.csv
  06_regression.py            regression, failed banks out (HC3, t p-values) → outputs/regression_main.*, scatter → outputs/figures/
  06b_robustness_drop_zion.py    main spec without ZION → outputs/regression_drop_zion.*
  06c_robustness_with_failed.py  main spec with SIVB and SBNY put back in → outputs/regression_with_failed.*
  06d_robustness_not_resubmitted.py  main spec on reports not resubmitted after the event → outputs/regression_not_resubmitted.*
  05b_asfiled_uninsured.py    10-K (as-filed) vs current uninsured deposits → outputs/asfiled_uninsured_comparison.csv
  06e_robustness_asfiled_uninsured.py  main spec with the as-filed uninsured share → outputs/regression_asfiled_uninsured.*
  07_build_presentation.py    class slides, every number read from outputs/ → Team-Helble-Final-Presentation.pptx
inputs/
  call_reports/               raw FFIEC bulk files (git-ignored; see README there for provenance)
  links/                      RSSD ↔ ticker links (hand map committed; raw NY Fed file git-ignored)
  prices/crsp/                CRSP returns from WRDS (git-ignored, WRDS license; README and provenance note committed)
temp/                       intermediate files (git-ignored, rebuilt)
outputs/                    final datasets, tables, figures (every reported number comes from here)
audits/                     self-audits per checkpoint, plus standalone checks (e.g. mdrm_check.md)
app.py                      Streamlit dashboard: Introduction, Methodology, Analysis, Interactive fragility screen
dashboard/                  fast-install entry point for the live dashboard: app.py (runs the root app.py) and a 2-package requirements.txt
dev/                        scratch work, test helpers, and the retired yfinance script with its old price snapshot (not part of the pipeline)
images/                     pictures used by PROPOSAL.md (dashboard mockup)
docs/                       reference only: course instructions (docs/course/) and internal planning notes (docs/internal/)
```

## How to run

Use Python 3.11 in a fresh virtual environment. `requirements.txt` pins every package to the exact version we tested.

```bash
python3.11 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install --upgrade pip
```

```bash
pip install -r requirements.txt
```

Upgrade pip first: an old pip can't use the ready-made packages on some Macs and tries to build them from source, which fails.

1. Download the inputs. The call reports are scripted: `python code/00_download_call_reports.py 2022Q4 12/31/2022`, and `2026Q3 09/30/2026` for the latest quarter (`inputs/call_reports/README.md`). The FFIEC NIC files are still manual (`inputs/links/README.md`).
2. Pull the CRSP returns. **This needs a WRDS login** (the script asks for your username and password and stores nothing; approve the Duo push). See `inputs/prices/crsp/README.md`.

```bash
python code/03b_download_crsp_v1.py
```
3. Rebuild every output, fake-data test first:

```bash
python run_all.py
```

Add `--download` to re-fetch every input a script can fetch, including the CRSP returns (asks for your WRDS login).

4. Open the dashboard:

```bash
streamlit run app.py
```

To test the measures code alone without real data:
```bash
python dev/make_fake_call_reports.py
python code/02_build_bank_measures.py FAKE 12312022
python dev/check_fake_bhc_measures.py   # compares to hand-computed answers
```

## Threats to validity (living list)

- **Survivorship:** the most fragile banks (SIVB, SBNY, FRC, PACW) failed or merged. Yahoo has no data for SIVB or CMA (Comerica, acquired by Fifth Third), which is why all returns now come from CRSP, which keeps delisted stocks.
- **One return source:** every bank and SPY use CRSP `ret` via WRDS (matched by PERMNO, not ticker). Rebuilding needs a WRDS login; the raw data cannot be shared.
- **CAR is a sum of simple daily abnormal returns.** For very large moves (WAL fell about 64% over the window) the sum is more negative than the compounded loss; a buy-and-hold abnormal return is a possible robustness check.
- **SIVB stopped trading after Mar 9, 2023** (halted Mar 10, then seized), so its `car_0_2` covers only day 0 (Mar 9). CRSP lists a Mar 10 return for SIVB, but it is a bid/ask quote with no trade (negative price), so the event study drops it, along with any other no-trade day. SBNY likewise covers days 0 and +1. Their CARs are not comparable to the other banks' three-day CARs; the `car_note` column in `outputs/analysis_sample.csv` flags them.
- **Failed banks are the shock, not a response to it.** SIVB and SBNY failed inside the event window, and their CARs cover fewer days, so they are flagged `failed_in_window` in `outputs/analysis_sample.csv` and left out of the main regression (instructor audit A1). In v0 (12 banks) SIVB alone flipped the sign of the loss-ratio slope. In the full sample, putting them back makes the uninsured slope steeper (`outputs/regression_with_failed.csv`).
- **"Today" screen uses the 12/31/2022 link table.** The dashboard's latest-quarter view (09/30/2026, `outputs/today_screen.csv`) sums the same bank subsidiaries as in 2022. 54 of the 305 sample holding companies no longer have a filing bank (failed, merged or delisted, e.g. SIVB, SBNY, FRC; CMA merged into FITB in Feb 2026, so FITB's numbers include Comerica's). Subsidiaries a holding company added after 2022 are not captured; that needs NIC relationships as of 2026.
- **Call reports resubmitted after the event (look-ahead):** the FFIEC bulk file holds the latest version of each 12/31/2022 report. 166 of the 305 full-sample holding companies (9 of the 12 v0 banks) have a bank that resubmitted after Mar 9, 2023, all after the FDIC's Jul 24, 2023 letter on uninsured deposits; so did 41% of all filers with assets ≥ $1B. The file shows when, not what changed. They are flagged `resubmitted_after_event` in `outputs/analysis_sample.csv`, and `code/06d` reruns the main spec without them: 135 banks, same signs (`outputs/regression_not_resubmitted.csv`, `specs_tried.md` #15). **As-filed check (11/23):** each bank's 10-K, filed Feb 2023, gives its uninsured deposits as the market saw them (`inputs/asfiled/`). Where the 10-K uses call-report scope, the current call report is higher for FITB (+27%) and KEY (+13%) and within 6% for PNC, TFC, WAL and ZION (`outputs/asfiled_uninsured_comparison.csv`). In v0, using the as-filed share moved the uninsured slope from −0.15 to −0.40 (`specs_tried.md` #11). As-filed values exist only for the 12 v0 banks, so the full-sample version (#16) barely differs from the main spec.
- **Entity mismatch:** the stock belongs to the holding company, but call reports are filed by the bank subsidiaries. We sum subsidiaries to the holding company using the link table.
- **RSSD → ticker link quality:** v0: all 21 link-table rows hand-checked (`audits/link_check_sheet.md`). v1: links are scripted from the NY Fed file and the FDIC's holding-company records. The script reproduces all 19 hand-checked v0 links exactly, and every step's count is in `outputs/v1_universe_counts.csv`. A random sample of 20 v1 links (seed 331) was hand-checked on FFIEC NIC, a source the script never used: 20 of 20 confirmed (`audits/link_check_v1.md`).
- **Unusual balance sheets kept in:** STT's uninsured share is 1.01 (the call report counts some deposits as uninsured that are not in total domestic deposits); SCHW and FRBK have loss ratios above 1; AMP reports zero uninsured deposits. These are reported values; dropping them after seeing the data would be choosing the sample after the fact. 3 holding companies just over $1bn (SSBI, HMNF, PNBK) report no uninsured deposits yet and are counted out of the regression.
- **Uninsured deposits (RCON5597)** are reported only by banks with at least $1B in assets.
- **AFS-to-HTM transfers:** losses locked in when a bank moved securities from AFS to HTM sit in equity (AOCI), not in HTM cost minus fair value, so the loss ratio understates fragility for those banks (Zions shows a negative HTM loss). Kept as a limitation; robustness check without ZION in `outputs/regression_drop_zion.csv` (`specs_tried.md` #5).
- **Illiquid small banks:** their returns are noisy. The team chose no liquidity floor (`DECISIONS.md`); the $1bn asset filter and the 200-trading-day filter remove the smallest and least-traded. A with/without-liquidity-floor run is a possible robustness row.
- **Day 0:** decided as Mar 9 (SVB's stock crashed). Mar 10 (SVB closed) is a possible robustness check.
- **Convenience sample (v0):** the 12 v0 banks were chosen knowing the outcome. v1 fixes this: every listed bank passing filters committed before any v1 data existed.
