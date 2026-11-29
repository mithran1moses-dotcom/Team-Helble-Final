# External findings, 2026-11-16

Evidence from outside the repo that bears on findings 10 and 17 in `audits/01_self_audit.md`.

**Prepared:** 2026-11-16, by Mithran Moses with Claude.
**Sources updated:** 2026-11-29, by Lucas Koranda with Claude Code: the two claims now rest on the primary documents (FDIC FIL-37-2023; Comerica's 8-K), as the instructor's CP2 audit asked. Trade-press figures that could not be checked against a primary source are labeled as such.
**Reviewed by a person:** Lucas Koranda, 2026-11-29. Read this file, opened the two primary sources (FDIC FIL-37-2023; Comerica's 8-K of 2026-02-02), and confirmed the two claims below.

No code, inputs or outputs changed. Every figure here comes from a public source outside the project and is cited at the bottom; nothing in this file traces to `outputs/`, which is why it lives in `audits/` and not in the README.

## 1. Finding 10 (call report amendments) is confirmed at the industry level

Finding 10 says: the FFIEC bulk files downloaded in Nov 2026 show the latest amended values, so if a bank amended its 12/31/2022 report after Mar 9, 2023 we use numbers the market did not have. It is marked "Plausible, not checked."

It is no longer only plausible. The restatement wave is documented, dated, and large:

- **Primary source.** On **July 24, 2023** the FDIC issued **FIL-37-2023**, "Estimated Uninsured Deposits Reporting Expectations". It says some banks had **incorrectly reduced** the uninsured deposits they reported on Schedule RC-O, in two ways:
  - by netting out deposits collateralized by pledged assets;
  - by excluding the intercompany deposit balances of subsidiaries.

  Banks that did so should **amend their call reports**, and they may revise up to three years or more. So corrections under the letter **raise** reported uninsured deposits.
- **Secondary source, not verified.** S&P Global Market Intelligence reported that by August 2023, 117 companies had restated their Q4 2022 uninsured deposit data, by a net $281.39 billion. Weiss Ratings reported a $125.34 billion adjustment for Bank of America. Both describe these as **declines**, which is the opposite of what the FDIC letter would produce, and we could not open the underlying data. **Treat these three numbers as unverified, and do not cite them.**
- **Our own bank-level check agrees with the FDIC letter's direction.** Compare each bank's 10-K, filed Feb 2023, with its current call report (`audits/amendments_check.md`, `outputs/asfiled_uninsured_comparison.csv`):
  - uninsured deposits are now **27% higher for FITB** and **13% higher for KEY**;
  - they moved less than 6% for PNC, TFC, WAL and ZION;
  - BAC's 10-K figure uses a different scope, so it cannot confirm or refute the reported BAC adjustment.

Q4 2022 is this project's measurement quarter, so the exposure is direct rather than theoretical.

Two consequences:

**The variable is vintage-dependent.** `uninsured_dep_share` is built from whatever vintage the extract carries. If it carries amended values, the numerator partly reflects a definition clarified in July 2023 and applied retroactively — information no investor had on March 9, 2023. This is a look-ahead channel that enters through the source's revision history, not through the code, which is why the merge and leakage checks (findings 17–19) all pass while this one stays open.

**The intercompany rule interacts with the aggregation step.** `code/02` sums dollars across subsidiaries before taking the ratio. If a subsidiary's deposits held at a sibling bank are counted as uninsured at the holding end, summing across subsidiaries of one parent can count the same balances twice. The parents at risk are the multi-subsidiary ones in `inputs/links/bank_link_v0.csv`: WFC (4 bank subsidiaries), JPM (3), and BAC, CMA, TFC and USB (2 each). This sharpens finding 21, which already notes the numerator and denominator are built from different subsidiary sets.

### Suggested extension to the v1 plan

The B2 plan for finding 10 is to check the POR file's "last updated" date for the 19 filing banks and, for any updated after Mar 9, 2023, find the originally filed values or flag the bank. That still holds. Two additions now that the cause is known:

1. Treat **July 24, 2023** as the date of interest alongside Mar 9, 2023. Amendments cluster after the FDIC letter, and an amendment that post-dates the letter is almost certainly a definitional restatement rather than a correction of a typo.
2. For the six multi-subsidiary parents, check whether intercompany balances are now included on both sides of the sum. If they are, the v1 robustness check for finding 21 should also report a version that nets them out.

**Status after this file:** finding 10 went from "Plausible, not checked" to "Real at the industry level".

**Update 2026-11-23:** the bank-by-bank check is now done (`audits/amendments_check.md`). The main bank of 9 of our 12 holding companies resubmitted its 12/31/2022 report after Mar 9, 2023, all after the FDIC letter. The data now carries a `resubmitted_after_event` flag, and there are two robustness rows (`specs_tried.md` #10–#11).

## 2. Why CMA is delisted (finding 17, and the PR #2 text)

Finding 17 and the Checkpoint 1 PR description both describe SIVB and CMA as delisted. For SIVB the reason is obvious. For Comerica it reads as an error, because Comerica traded on the NYSE throughout 2023 and was never seized.

It is not an error. **Comerica's merger into Fifth Third Bancorp closed on February 1, 2026**, ending Comerica's existence as an independent public company. Shareholders received 1.8663 Fifth Third shares per Comerica share, and Comerica common and Series B preferred stock were delisted from the NYSE. The all-stock deal was announced in October 2025 and created the ninth-largest U.S. bank, at roughly $294 billion in assets.

So the November 2026 failure to pull CMA from Yahoo and Nasdaq was caused by a 2026 corporate action, not by anything in March 2023. CRSP retains delisted securities permanently, which is why it was the correct source for both banks even though they left the tape for completely different reasons — and why the PERMNO-through-PERMCO match described in finding 17 is the right matching strategy.

**No effect on the event study.** Comerica and Fifth Third were independent companies in March 2023, every measure is taken at 12/31/2022, and the returns used are the ones those two separate securities actually produced. Nothing in `code/03`–`code/06` needs to change.

Worth stating in the write-up anyway: "delisted" sitting next to SIVB invites a reader to assume Comerica failed too.

## 3. Consequence for the "fragile today" question

FITB and CMA are both in the 12-bank sample, and since February 2026 they are one company.

The README's second question — using the same measures, which listed banks look most fragile **today** — and the dashboard's Interactive fragility screen both present the 12-bank roster as a current view. Two of those rows are now the same institution, and one of them no longer trades.

Options, in increasing order of effort:

1. Label the screen and the README question explicitly as a March 2023 snapshot rather than a current view. One sentence, no code.
2. Add a note on the CMA row recording the February 2026 merger into Fifth Third.
3. Treat "fragile today" as a v1 question needing a current call-report pull and a current roster. This is the honest version and is well beyond v0 scope.

Option 1 is the minimum before anyone demonstrates that tab.

**Update 2026-11-21:** option 3 is done (commit `9932a41`, instructor audit A3). The screen now opens on the 09/30/2026 call reports, with the report date shown. CMA and SIVB are named as no longer independent filers, and FITB's numbers include Comerica's.

## Sources

**Primary sources** (checked 2026-11-29):

| Claim | Source |
|---|---|
| FDIC, Jul 24, 2023: some banks wrongly reduced estimated uninsured deposits (collateralized deposits, subsidiaries' intercompany deposits) and should amend their call reports | [FDIC FIL-37-2023, "Estimated Uninsured Deposits Reporting Expectations"](https://www.fdic.gov/news/financial-institution-letters/2023/estimated-uninsured-deposits-reporting-expectations) |
| Comerica merged into Fifth Third on Feb 1, 2026; 1.8663 Fifth Third shares per Comerica share; NYSE delisting | [Comerica Inc., Form 8-K filed 2026-02-02 (Items 2.01, 3.01), SEC EDGAR](https://www.sec.gov/Archives/edgar/data/28412/000119312526032627/d91282d8k.htm) |
| Each bank's uninsured deposits as filed in Feb 2023 | 2022 10-Ks on SEC EDGAR, listed in `inputs/asfiled/uninsured_10k_2022q4.csv` |

**Secondary sources: not verified against a primary document, do not cite:**

| Claim | Source |
|---|---|
| 117 companies restated Q4 2022 uninsured deposits, net −$281.39bn (direction conflicts with FIL-37-2023) | [S&P Global Market Intelligence, 2023-08](https://www.spglobal.com/market-intelligence/en/news-insights/articles/2023/8/banks-race-to-restate-uninsured-deposit-totals-after-fdic-guidance-76988676) |
| Bank of America's $125.34bn downward adjustment | [Weiss Ratings](https://weissratings.com/en/weiss-ratings-daily/weiss-bank-ratings-filter-the-fluff) |
| Deal announced Oct 2025, ninth-largest U.S. bank, ~$294bn assets | [Fifth Third closing announcement via Nasdaq, 2026-02-02](https://www.nasdaq.com/press-release/fifth-third-completes-merger-comerica-become-9th-largest-us-bank-2026-02-02) |
