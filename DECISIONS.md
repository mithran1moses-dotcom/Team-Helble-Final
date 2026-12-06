# Team Helble — v0 Decisions & Changes

Running log of decisions and changes for the Bank Fragility project (Seed 6). Owner of schema: Mithran (A).

## Corrected deadlines (from course instructions, updated Nov 5)

- **v0 checkpoint + proposal (HW8): Sat Nov 14.** Not Mon Nov 9 / Thu Nov 12 as in the original plan doc.
- **v1 full-sample results: Sat Nov 21.** Not Nov 19.
- Working groups to fix audit findings: Tue Nov 24.
- Presentations: Dec 1 / Dec 3.
- v0 must include: whole pipeline on a small sample, dashboard skeleton, and `audits/01_self_audit.md`. The proposal is written from the working v0.

## Event window

- **No course requirement** on the window. Seed 6 only says "CAR around March 2023".
- **Decided: main window March 9–13, 2023 = trading days 0 to +2, day 0 = March 9.**
- Column name: `car_0_2` (replaces the README's `car_0_5`).
- Reason: captures the run, seizure, Signature closure and backstop; avoids the March 15 Credit Suisse shock; less noise.
- Longer window (e.g. 0 to +4) can be a robustness check, logged in `specs_tried.md`.
- Decided for v0: estimation window ends before 2023 (as in the README). Can revisit for v1.

## Sample

- **Decided: 12 banks for v0:** JPM, BAC, WFC, USB, PNC, TFC, FITB, KEY, ZION, WAL, CMA, SIVB.
- The README says \~100 banks; that is the v1 target, not v0. PACW is not in v0.
- **Unit of observation: bank holding company.** Collapse subsidiaries: sum dollar amounts across each holding company's bank subsidiaries first, then compute ratios.

## v1 full sample (decided Nov 29, before any v1 data were pulled; instructor audit B1)

Written down and committed before the universe, the CRSP pull or any v1 regression exists, so the sample cannot be chosen after seeing results. Decided by Lucas Koranda for the team.

**Universe and filters, applied in this order. Each step reports how many holding companies it keeps and drops.**
1. **Listed bank holding companies (or listed banks with no holding company).** Every entity with an RSSD in the NY Fed CRSP-FRB link file whose link is valid on 2022-12-31, mapped to its CRSP PERMCO.
2. **Files a 12/31/2022 call report through at least one bank.** Subsidiaries come from the FDIC BankFind API: every FDIC-insured bank whose holding company (`RSSDHCR`) is the entity on 2022-12-31, or the entity itself if it is a bank.
   - Banks owned by another bank are dropped, because they are already inside the parent's call report.
   - This replaces the hand-downloaded NIC files used in v0. It is fully scripted, and v0's FDIC cross-check matched NIC on all 21 rows.
3. **Total assets ≥ $1 billion.** Summed over the holding company's banks, from the 12/31/2022 call reports. This is the cutoff above which banks report uninsured deposits (RCON5597), our main measure.
4. **Common stock traded on 2023-03-08,** the day before day 0. CRSP share code 10 or 11, with a real trade that day (price > 0, not a bid/ask quote).
5. **At least 200 trading days with a real trade in 2022,** enough to estimate the market model.
6. **Failed inside the event window:** out of the main spec, as already decided (SIVB, SBNY). FRC failed on May 1, 2023, outside the window, so it stays in.

**Considered and not applied: a liquidity floor** (e.g. median 2022 daily dollar volume). The team chose not to use one. Filters 3 and 5 already remove the smallest and least-traded banks. Illiquid small banks stay listed in the README threats, and a with/without-liquidity-floor run can be added later as a logged robustness row.

**Clarifications (Nov 29).** Spotted after the CRSP pull and before the regression ran; written down here afterwards. No rule was changed.
- Filter 1 takes every entity in the NY Fed link file, as written. That includes 38 savings-and-loan (thrift) holding companies and a few listed banks with no holding company, alongside the bank holding companies. They own insured banks that file call reports, so the measures apply. "Holding companies" in the README covers all of them.
- 3 holding companies pass filter 3 but report no uninsured deposits: SSBI, HMNF and PNBK, each just over $1bn. The call report's $1bn reporting threshold uses the prior year's assets. Without the main measure they cannot enter the regression. They are counted as their own step in `outputs/v1_universe_counts.csv`, not dropped silently.
- Unusual but reported values stay in: STT (uninsured share 1.01), SCHW and FRBK (loss ratio above 1) and AMP (zero uninsured). Dropping them after seeing the data would be choosing the sample after the fact.

**Who runs what.**
- The CRSP pull (`code/03`) needs a WRDS login, so a teammate with WRDS access runs it. Raw CRSP files stay git-ignored under the license.
- Everything else is scripted and runs without a login.
- The main spec, standard errors and robustness rows are unchanged from v0 (`specs_tried.md` #6–#11); only the sample changes.

## Failed-bank rule and inference (decided Nov 21, instructor audit A1 and A2)

- **Banks that failed inside the event window (Mar 9–13, 2023) are out of the main regression:** SIVB (seized Mar 10) and SBNY (closed Mar 12; v1 only). Their collapse is the shock, not a reaction to it, and SIVB's CAR covers day 0 only.
- They stay in `outputs/analysis_sample.csv`, flagged by the column `failed_in_window`, and are reported in a robustness run with them put back in (`code/06c_robustness_with_failed.py`).
- FRC failed May 1, 2023, outside the window, so this rule keeps it in. Team to confirm before the v1 run.
- **Standard errors: HC3 with t-based p-values** (`fit(cov_type="HC3", use_t=True)`), replacing HC1 with normal p-values, for every regression.

## Resubmitted call reports (decided Nov 23, instructor audit B3)

- The FFIEC bulk file holds the latest version of each 12/31/2022 call report. `code/02` keeps each bank's last-resubmission date (`last_updated`) and the latest date among a holding company's banks (`last_updated_max`).
- `code/05` sets `resubmitted_after_event` = `last_updated_max` after Mar 9, 2023 (day 0). In v0 that is 9 of 12 holding companies (`audits/amendments_check.md`).
- The main spec keeps these banks; we have no as-filed values to replace them with. `code/06d_robustness_not_resubmitted.py` reruns the main spec without them. It needs at least 10 banks, so it is not estimated at v0 (2 banks) and runs in v1.

## Loss ratio

- **Decided: main measure = (HTM loss + AFS loss) / (total equity + AFS loss).** Follows Jiang, Matvos, Piskorski & Seru (2023).
- AFS losses are added back to the denominator because they are already deducted from book equity.
- Robustness: HTM loss only. Column names: main = `unreal_loss_to_adj_equity`; robustness = `htm_loss_to_equity`. CAR column = `car_0_2`.
- ~~Change needed in `code/02_build_bank_measures.py`: currently divides by plain `total_equity`.~~ Done 11/7: the code now uses (total equity + AFS loss).
- **Decided (Nov 14): AFS-to-HTM transfer losses stay a stated limitation; we do not add them back.** When a bank moves securities from AFS to HTM, the loss at the transfer sits in equity (AOCI), not in HTM cost minus fair value, so its loss ratio is understated (Zions shows a negative HTM loss). Robustness check: the main regression without ZION (`code/06b_robustness_drop_zion.py`, `specs_tried.md` #5).

## Data source

- **Decided (Nov 9): stock returns now come from CRSP via WRDS for all 12 banks and SPY, replacing yfinance.** Reasons: consistency (one source for every bank) and to include delisted banks (SIVB, CMA), which Yahoo does not have.
- SPY stays the market benchmark, now also pulled from CRSP (PERMNO 84398).
- Banks are matched by **PERMNO via the PERMCO** in the NY Fed CRSP-FRB link file, never by ticker (delisted tickers can be reused).
- CRSP delisting returns are included where they apply. SIVB's delisting record (Mar 10, 2023) has no delisting return, so none is added.
- **Decided (Nov 9): days with no trade (CRSP price < 0, a bid/ask quote) are dropped.** This removes SIVB's quote-based Mar 10 return (−62.9%), so SIVB's CAR covers day 0 only.
- Rebuilding the returns needs a WRDS login (`code/03_download_crsp.py`). Raw CRSP files are git-ignored (license); only derived results go in `outputs/`.
- The old yfinance script is kept in `dev/` for reference only.

## Dashboard

- **Decided: Streamlit** (`app.py`), not an HTML page. Short Python is easier for every teammate to explain, which the course requires.
- Four tabs: Introduction, Methodology, Analysis (regression + scatter), Interactive fragility screen.
- Decided: skip the toy CSV. Mithran (A) takes care of all dashboard work through Saturday, Nov 14, on his own schedule. Risk: the app can't show data until the real merged file exists.

- **Decided (Dec 6): two live versions of the same dashboard.** The full pinned `requirements.txt` (audit A4) made Streamlit Cloud install 69 packages before every start, though `app.py` only imports pandas and streamlit.
  - Fast version (listed first in the README): entry point `dashboard/app.py`, which runs the root `app.py`, so there is one copy of the dashboard code. Streamlit Cloud installs `dashboard/requirements.txt` (pandas and streamlit at the same pinned versions; 34 packages in all).
  - Reproducible version: entry point `app.py`, installs the full root `requirements.txt`, unchanged. Slower to start.
  - Trade-off: the fast version pins only its two direct packages, so their dependencies are resolved at install time. For exact versions of everything, use the root file.

**Instruction for the coding agent (Claude Code):** the repo will be audited and every teammate must explain every step. Keep code short and plain Python, one clear purpose per section, a comment above each block saying what it does and why, no clever tricks or unused code. After each section, summarize in plain English what was built.

## Data work

- **Decided: Mithran builds the fundamentals data (link table, call reports, ratios) and the returns data (prices, event study) himself, with a coding agent.**
- Builds on the existing `code/02_build_bank_measures.py`.
- Teammates still need to be able to explain this code for the audit.

## Changes needed in repo (all done 11/7)

- README: rename `car_0_5` to `car_0_2`, update window definition, sample size for v0, loss-ratio denominator.
- `02_build_bank_measures.py`: adjust denominator; add holding-company aggregation; add HTM-only ratio.
- Add `DECISIONS.md` (this doc) and `CLAUDE.md` (agent instructions, "Mithran Moses, 11/7" at the top, tells the agent to read `DECISIONS.md` first) to the repo root. Add required files the course lists: `run_all.py` (or README run steps), `specs_tried.md`, `STATUS.md`, `audits/01_self_audit.md`.

## For the report / self-audit

- Convenience sample chosen knowing the outcome; v1 uses all listed banks.
- Survivorship: SIVB, SBNY, FRC, PACW failed or merged.
- SIVB stopped trading after Mar 9 (halted Mar 10, then seized), so its CAR covers only day 0. CRSP's Mar 10 return is a quote with no trade and is dropped (see "Data source").
- Uninsured deposits only reported by banks with at least $1B in assets.
- Window choice justified against news timeline; Credit Suisse on Mar 15.
- Loss-ratio choice and double-counting adjustment.
- Holding company vs. subsidiary aggregation method.
