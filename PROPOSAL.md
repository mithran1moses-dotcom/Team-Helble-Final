# Bank Fragility: SVB, and Who's Next



## Team Helble

#### Marc Chammas, Mithran Moses, Lucas Koranda, Riley Stone

## Question:
##### When Silicon Valley Bank failed on March 10, 2023, did publicly traded U.S. banks with higher uninsured deposit shares and larger unrealized securities losses suffer steeper stock market drops, and which listed banks look most vulnerable on those same measures today?

### Reasoning/Rationale for Question Choice

Silicon Valley Bank’s collapse mattered well beyond one bank. It shook U.S. financial markets and hit the tech sector that relied on SVB. We wanted to study it with an event study to see which measurable traits, such as uninsured deposits and bond losses, separated the banks the market punished from the ones it didn’t, and whether those traits could help flag other banks that look like SVB.

## Who and How We Benefit from the Answer

**Bank supervisors (Federal Reserve, FDIC, OCC)**: Supervisors often have limited examining time, resulting in a delegated system to decide which banks to look at first. SVB’s failure is a prime example of when that ordering system is wrong. A bank with mostly uninsured deposits has no deposit insurance holding its customers to them. Those types of depositors can leave within hours if they so choose. Banks with large unrealized losses on bonds have to end up selling at a loss to meet withdrawals. This turns paper losses into real ones. A method that finds banks with both traits can tell supervisors where a run is most likely to start. This is important beyond one single bank. A failure at one specific bank can push depositors to pull money from similar ones. In March 2023, it was observed that this pattern of behavior led regulators to step in with a federal backstop for all depositors. The sooner a supervisor can see the risk, the more money they save. They can proactively push to raise capital and change liquidity requirements through exams, before it becomes an emergency that costs the deposit insurance fund and taxpayers more.

**Institutional bank investors and risk managers:** A few risks play into repricing including a deposit run, and mark-to-market solvency risk. SVB had both at once and its stock lost most of its value within one to two days. An investor could flag the combination from public call reports and could have had time to cut the position, hedge it, or demand a higher return for holding it. Risk managers at funds, banks and insurers face the same problem because they hold many banks at once and need to see which ones move together in a panic.


## Hypothesis

Banks with more uninsured deposits and larger bond losses will not necessarily have worse returns because other banks with similar high amounts surely have a way to handle such balances.

In the full sample, this should be incorrect if the uninsured deposit share or the loss ratio are statistically significant and clearly negative, indicating that banks with the same structure as SVB truly did fall more.

## Why We Chose SVB

When discussing the innovation ecosystem, in particular Silicon Valley and the Bay Area at large, the main stakeholders that are discussed most prominently are startups and the venture capitalists, but what is not discussed is who holds the VC funds, and who holds the startup funds: banks like SVB, who often fly under the radar. Given the amount of coverage, study and scrutiny of the 2008 financial crisis, we as a team felt that the SVB banking crisis, which was the largest since 2008, deserved more attention and analysis to see if we can learn some lessons from the past and apply them to today, where VC rounds and startups are getting increasingly large.


## Necessary Data

##### **Unit of Observation**: A singular publicly traded U.S. Bank Holding Company (`bhc_rssd`).
*Rationale*: Stock tickers belong to the parent holding company while quarterly Call Reports are filed by individual bank subsidiaries. To derive this number, we sum subsidiary balance sheets up to `bhc_rssd` first and compute financial ratios afterward. (ex. 12 holding companies in v0 aggregate 21 underlying bank subsidiaries; in the final run, the 300 holding companies in the main regression aggregate 365 bank subsidiaries).

| Column | Role | Definition |
|---|---|---|
| `ticker`, `bhc_rssd` | Identifiers | Stock ticker and unique Federal Reserve holding company ID |
| `uninsured_dep_share` | Key Predictor | Uninsured deposits divided by total deposits |
| `unreal_loss_to_adj_equity` | Key Predictor | Main loss measure: $(\text{HTM loss} + \text{AFS loss}) / (\text{Book equity} + \text{AFS loss})$ |
| `htm_loss_to_equity` | Robustness | Held-to-maturity securities loss divided by book equity |
| `total_assets` | Control | Total consolidated bank assets (entered as `log_total_assets`) |
| `car_0_2` | Outcome | Cumulative abnormal stock return summed over March 9, 10, and 13, 2023 |

*Accounting note:* Both HTM and AFS losses count in the numerator because both become a real loss if a run forces the bank to sell. We added AFS losses back to book equity in the denominator because GAAP equity already subtracts them. This is so each loss is only counted once (Jiang, Matvos, Piskorski & Seru, 2023).

### Real Sample Rows from v0 Dataset ($ in Thousands)

| ticker | total_assets | uninsured_dep_share | unreal_loss_to_adj_equity | htm_loss_to_equity | car_0_2 |
|---|---:|---:|---:|---:|---:|
| SIVB | 209,026,000 | 0.939 | 0.983 | 0.981 | −0.571 (day 0 only) |
| JPM | 3,202,004,920 | 0.536 | 0.150 | 0.121 | −0.017 |
| ZION | 89,544,919 | 0.498 | 0.232 | −0.023 | −0.358 |

Zions is one of only two banks in the final 300-bank sample (with Equity Bancshares, EQBK) with a negative HTM loss. This shows its held-to-maturity bonds were worth slightly more than cost. We have to keep this sign instead of rounding it up to zero because the gain is small next to its $1.6 billion in AFS losses.

### Sample Period
* **Primary event window (MVP):** **March 9, 10, and 13, 2023** Trading days `0` to `+2`. Day 0 captures SVB's initial stock collapse whereas Day +1 captures its FDIC seizure on March 10. Day +2 captures the Monday market reaction to Signature Bank's Sunday closure and federal backstop. It stops before Credit Suisse's crisis on March 15.
* **Stretch event window (not pursued):** **May 1, 2023** First Republic Bank's failure, paired with `03/31/2023` (Q1 2023) Call Reports.
* **Estimation window:** **Calendar year 2022**. Daily market model against `SPY`.
* **Balance-sheet snapshot dates:** **`12/31/2022` (Q4 2022)** for the March 2023 event study, and **`09/30/2026` (Q3 2026)**. These are the latest published quarterly filings for the live current-day fragility screen.

### Sample Conditions
* **Industry & listing status:** Publicly traded U.S. bank holding companies matched between FFIEC regulatory filings and CRSP equity returns.
* **Sample scale:** A 12-bank verification sample (`JPM`, `BAC`, `WFC`, `USB`, `PNC`, `TFC`, `FITB`, `KEY`, `ZION`, `WAL`, `CMA`, `SIVB`) in v0. The final run uses every eligible listed U.S. bank holding company: 343 with a NY Fed link narrow to **300** in the main regression (every step counted in `outputs/v1_universe_counts.csv`).
* **Asset reporting cutoff:** Only banks with at least \$1 billion in total assets report uninsured deposits on Call Reports, so banks below \$1 billion have no uninsured deposit data.
* **Return history & trading:** Banks must have traded on March 8, 2023 (the day before the event) and have at least 200 days of 2022 daily returns to estimate market-model betas. The team decided against a market-cap or trading-volume floor (`DECISIONS.md`, "v1 full sample").

### Must-Have and Nice-to-Have Variables
* **Must-have variables:** We need to collect data on daily bank stock returns, `SPY` daily market returns, uninsured deposits, total deposits. Also track HTM and AFS amortized cost and fair value, book equity, and total assets.
* **Nice-to-have variables:** It would be good to have market capitalization and average daily dollar trading volume (to filter out illiquid micro-cap banks) and a second event window around First Republic's collapse on May 1, 2023. Neither was used in the final run.

### Data Possessed and Needing Acquisition
* **What we have (final run):** Q4 2022 (`12/31/2022`) and Q3 2026 (`09/30/2026`) FFIEC Call Reports, the NY Fed CRSP–FRB crosswalk, the FDIC's 12/31/2022 bank-to-holding-company records, and daily CRSP returns (including delisted banks) for all 314 holding companies with assets of $1 billion or more.
* **What we still need:** Nothing for the main analysis. Q1 2023 (`03/31/2023`) Call Reports would only be needed for the First Republic stretch event, which we did not pursue.

### Plan to Collect Data Moving Forward
* **Balance sheets:** Download the free single period Call Reports (Tab-Delimited file) bulk zip files directly from the FFIEC Central Data Repository (`cdr.ffiec.gov/public/pws/downloadbulkdata.aspx`) for `12/31/2022` and `09/30/2026`.
* **Regulatory-to-equity links:** The NY Fed CRSP–FRB link crosswalk (`newyorkfed.org/research/banking_research/crsp-frb`) maps each listed holding company `bhc_rssd` to its stock (`PERMCO`/`PERMNO`). In the final run, each bank subsidiary is mapped to its parent through the FDIC BankFind API's 12/31/2022 holding-company field (`RSSDHCR`), which replaced the hand-downloaded FFIEC NIC files used in v0.
* **Stock returns:** Query CRSP daily stock files via Wharton Research Data Services (WRDS), which retains delisted banks (SIVB, SBNY, FRC, PACW, CMA) so failed institutions are not dropped. Stocks are matched by PERMNO via PERMCO (can never be by ticker, as delisted tickers can be reused) and benchmarked against SPY (PERMNO 84398) from CRSP. This includes CRSP delisting returns.

### Raw Inputs and Storage

| Raw Input | File Format & Source | Location in Repo |
|---|---|---|
| Quarterly Call Reports (`12/31/2022`, `09/30/2026`) | Tab-delimited `.txt` schedules (FFIEC CDR) | `inputs/call_reports/` |
| Bank-to-BHC & Ticker Crosswalks | `.csv` link tables (NY Fed & FDIC BankFind; FFIEC NIC in v0) | `inputs/links/` |
| Daily Bank & SPY (PERMNO 84398) Returns | .parquet/.csv extracts (CRSP via WRDS, matched by PERMNO, with delisting returns) | `inputs/prices/crsp/` (licensed, gitignored) |

---

## Method & Transformation Pipeline

### High-Level Pipeline (`python run_all.py`)
Running `python run_all.py` rebuilds every intermediate table, regression output, and chart from scratch:

| Step | Script in `code/` | Transformation |
|---|---|---|
| 1 | `01a_download_nyfed_link.py`, `01c_download_fdic_holders.py`, `01d_build_link_table_v1.py` | Map each stock (`PERMCO`) to its parent `bhc_rssd` and collect all child bank subsidiaries (`12 BHCs -> 21 subsidiaries` in v0 with `01b`; `327 BHCs -> 392 subsidiaries` in the final run) |
| 2 | `02_build_bank_measures.py` | Sum subsidiary Call Reports to `bhc_rssd` and compute `uninsured_dep_share`, `unreal_loss_to_adj_equity`, and `htm_loss_to_equity` |
| 3 | `03b_download_crsp_v1.py` | Pull 2022–2023 daily returns (including delisting returns) for sample banks and `SPY` via WRDS |
| 4 | `04b_event_study_v1.py` | Fit 2022 market-model betas against `SPY`, drop CRSP no-trade days (`price < 0`), and sum abnormal returns into `car_0_2` |
| 5 | `05_build_analysis_sample.py` | Merge `12/31/2022` balance-sheet ratios with `car_0_2` into one clean row per BHC and apply the trading filters |
| 6 | `06_regression.py` | Estimate the cross-sectional regression and export `outputs/regression_main.csv`, `regression_main.txt`, and `outputs/figures/scatter_loss_vs_car.png` |
| 7 | `05c_today_screen.py` | Apply Step 2 fragility ratios to the `09/30/2026` Call Report for the live dashboard screen |

### Statistical Model & Why It Fits
To test whether unrealized securities losses amplify the stock-price penalty of uninsured deposit reliance during the March 2023 crisis, we estimate cross-sectional OLS regressions across all publicly traded U.S. BHCs ($N = 300$ in the final run) using pre-crisis `12/31/2022` balance-sheet characteristics:

$$\text{CAR}_i = \alpha + \beta_1 \text{UninsuredShare}_i + \beta_2 \text{LossRatio}_i + \beta_3 \left(\text{UninsuredShare}_i \times \text{LossRatio}_i\right) + \gamma' \mathbf{X}_i + \varepsilon_i$$

* **Dependent Variable ($\text{CAR}_i$):** Cumulative abnormal return over March 9, 10, and 13, 2023 (days 0 to +2), estimated via a market model against SPY over calendar year 2022 (251 trading days).
* **Key Regressors:** $\text{UninsuredShare}_i$ (uninsured domestic deposits / total deposits) and $\text{LossRatio}_i$ (AFS + HTM unrealized losses / (book equity + AFS losses)), plus their interaction $\text{UninsuredShare}_i \times \text{LossRatio}_i$. A negative $\beta_3$ confirms that run sensitivity steepens as mark-to-market losses erode capital buffers.
* **Controls ($\mathbf{X}_i$):** Log total assets, with HC3 heteroskedasticity-robust standard errors and t-based p-values. The final run reports the additive model (no interaction term), with every specification logged in `specs_tried.md`.

#### Rationale for a Tight Three-Day Cross-Sectional Regression
Short event windows isolate the market’s immediate reaction to run risk from unrelated shocks. Over the three trading days March 9, 10, and 13, 2023, banks’ balance sheets are fixed at their `12/31/2022` values. Management has no time to raise capital or restructure bond portfolios, meaning cross-sectional return differences reflect how investors judged each bank’s pre-existing exposure. A longer window would mix that initial repricing with new information. Examples include the Credit Suisse shock on March 15 and banks actively changing their positions. Comparing banks against each other in a cross-section directly tests whether uninsured deposit share and unrealized bond losses explain which banks were punished more. This is all after controlling for bank size.


### Forward Looking Vulnerability Screen (`05c_today_screen.py`)
As built, `05c_today_screen.py` computes the same two ratios from the `09/30/2026` FFIEC Call Reports for the 251 sample holding companies that still file (`outputs/today_screen.csv`), and the dashboard lets users filter them with minimum-share sliders. The three outputs below were the original plan and were not built:
1. **Model-Implied Crisis CAR ($\widehat{\text{CAR}}_{i,\text{2026Q3}}$):** Applies the fitted March 2023 regression coefficients ($\hat{\alpha}, \hat{\beta}_1, \hat{\beta}_2, \hat{\beta}_3, \hat{\gamma}$) to each BHC's `09/30/2026` ratios and controls to rank banks by predicted crisis decrease.
2. **Pre-Crisis Benchmarked Z-Score:** Standardizes `09/30/2026` uninsured deposit share and loss ratio against the fixed `12/31/2022` cross-sectional distribution to flag banks exceeding the 90th percentile of pre-crisis fragility (and compares each bank directly to `SIVB`, `SBNY`, and `FRC` as of `2022Q4`).
3. **2×2 Quadrant Assignment:** Categorizes every BHC into *Dual Fragility*, *Funding-Exposed*, *Rate-Exposed*, or *Resilient* using `2022Q4` 75th-percentile thresholds to power the watch-list filters in our dashboard.

## Threats & Auditor Checks

| Potential Auditor Critique | How Our Design Handles It |
|---|---|
| **Call-report timing / look-ahead bias** | Event-study predictors come strictly from `12/31/2022` filings (and `03/31/2023` for the May 1 First Republic stretch event), ensuring zero post-shock information leaks into predictors. |
| **ID link quality** | We join the FDIC's subsidiary-to-parent records with the NY Fed CRSP–FRB crosswalk, report every step's count, and hand-check the links. In v0 all 21 links were checked against NIC and FDIC records (`audits/link_check_sheet.md`); in the final run, 20 randomly drawn links were checked on NIC, 20 of 20 confirmed (`audits/link_check_v1.md`). |
| **Small, illiquid banks with noisy returns** | Banks under $\$1\text{B}$ are excluded because they do not report uninsured deposits. Banks must have traded on March 8, 2023 and on at least 200 days in 2022. There is no market-cap or volume floor (a team decision in `DECISIONS.md`). |
| **Survivorship bias** | Switching from `yfinance` to CRSP via WRDS retains delisted and failed banks in the sample (`SIVB` and `CMA` in v0; `SBNY`, `FRC` and `PACW` in v1). |
| **SIVB trading halt after March 9** | `SIVB` had no trades on March 10 (`price < 0` in CRSP) prior to FDIC receivership, so `04_event_study.py` drops March 10 and `SIVB`'s CAR reflects day 0 only. Banks that failed inside the event window (`SIVB`, `SBNY`) are left out of the main regression and put back in as a robustness check (`specs_tried.md` #13). |
| **Partial subsidiary reporting** | Only bank subsidiaries with at least $1 billion in assets report uninsured deposits, but total deposits are summed over every subsidiary. A holding company with a non-reporting subsidiary (JPM, CMA and WFC in v0) can therefore have its uninsured share understated. In the final run this applies to 19 of the 300 holding companies; the reporting-subsidiaries-only comparison was not run. |
| **Specification searching & LLM leakage** | Every regression and chart specification is logged in `specs_tried.md`. A coding agent helped write pipeline scripts verified against hand-computed fake-data tests; no LLM generates data or estimates. |

## Dashboard Mockup

![dashboard_mockup.png](images/dashboard_mockup.png)


Our public-facing Streamlit dashboard (`app.py`) organizes our findings across four pages:
1. **Overview:** Plain-English summary of the SVB run mechanism and key takeaways for supervisors and investors.
2. **Methodology:** Step-by-step walkthrough of subsidiary aggregation, ratio formulas, and the 2022 market-model event study.
3. **March 2023 Results:** Cross-sectional regression table (`outputs/regression_main.csv`) and interactive scatter plot (`outputs/figures/scatter_loss_vs_car.png`) mapping `unreal_loss_to_adj_equity` against `car_0_2` sized by `uninsured_dep_share`.
4. **Current Bank Fragility Screen:** A sortable, filterable ranking of today's listed U.S. banks using **`09/30/2026` (Q3 2026)** Call Report data.
