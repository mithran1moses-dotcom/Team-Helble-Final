# v1 link hand check (instructor audit B1)

The CP3 audit asked for "a hand-checked sample of links" for the full sample. Each link was built by a script (`code/01d`): the NY Fed CRSP-FRB file maps the listed company (CRSP PERMCO) to its RSSD, and the FDIC's 12/31/2022 records (RSSDHCR) give the banks it owns. This file checks a random sample of those links against a source the script never used, **FFIEC NIC** (the Fed's National Information Center).

**The sample.** `dev/build_link_check_v1.py` drew 20 rows of `inputs/links/bank_link_v1.csv` at random (seed 331), written to `audits/link_check_v1_sample.csv`. It drew only from v1-only links: banks of holding companies in the main regression, leaving out the 12 v0 companies, whose 21 links were already hand-checked (`audits/link_check_sheet.md`). The pool is 347 links of 289 holding companies; the 20 drawn rows cover 19 companies, from Goldman Sachs to Ames National.

**Prepared:** 2026-11-30, by Lucas Koranda with Claude Code.

## How to check a row (about 2 minutes each)

1. Open the row's **bank** link (NIC). **Set the page's date to 12/31/2022.** If the link fails (the bank has since closed or merged), search the RSSD at <https://www.ffiec.gov/npw>, or use the **FDIC** link as a fallback and say so in *Notes*.
2. Confirm three things:
   - the bank's name matches and it is **active** on 12/31/2022;
   - in **Organization Hierarchy**, its *top* parent is the holding company in the table, with the same RSSD (row 7, First Republic, should have no parent: the bank itself is the listed company);
   - the holding company is the listed company with that **ticker** (open the **holder** link, or look up the ticker's company name).
3. Tick ☐ → ☑ and write anything odd in *Notes*. If a row fails, write what NIC shows instead; don't fix the table by hand.

## The 20 rows

| # | Ticker | Holding company (RSSD) | Bank (RSSD) | Look up | Checked | Notes |
|---|---|---|---|---|---|---|
| 1 | ATLO | AMES NATIONAL CORPORATION (1202258) | UNITED BANK & TRUST CO. (3103591) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3103591) · [holder](https://www.ffiec.gov/npw/Institution/Profile/1202258) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/57391) | ✅  | |
| 2 | BHLB | BERKSHIRE HILLS BANCORP INC (2333663) | BERKSHIRE BANK (473501) | [bank](https://www.ffiec.gov/npw/Institution/Profile/473501) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2333663) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/23621) | ✅ | |
| 3 | BPOP | POPULAR, INC. (1129382) | BANCO POPULAR DE PUERTO RICO (940311) | [bank](https://www.ffiec.gov/npw/Institution/Profile/940311) · [holder](https://www.ffiec.gov/npw/Institution/Profile/1129382) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/34968) | ✅ | |
| 4 | CFFI | C&F FINANCIAL CORPORATION (2183493) | CITIZENS AND FARMERS BANK (928421) | [bank](https://www.ffiec.gov/npw/Institution/Profile/928421) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2183493) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/10363) | ✅ | |
| 5 | FCBC | FIRST CMNTY BANCSHARES INC (1478017) | FIRST COMMUNITY BANK (2353595) | [bank](https://www.ffiec.gov/npw/Institution/Profile/2353595) · [holder](https://www.ffiec.gov/npw/Institution/Profile/1478017) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/13012) | ✅ | |
| 6 | FNWB | FIRST NORTHWEST BANCRP (4438366) | FIRST FED BANK (403179) | [bank](https://www.ffiec.gov/npw/Institution/Profile/403179) · [holder](https://www.ffiec.gov/npw/Institution/Profile/4438366) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/28405) | ✅ | |
| 7 | FRC | no parent (the bank is the listed company) | FIRST REPUBLIC BANK (4114567) | [bank](https://www.ffiec.gov/npw/Institution/Profile/4114567) · [holder](https://www.ffiec.gov/npw/Institution/Profile/4114567) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/59017) | ✅ | Active December 31, 2022, but closed on May 1, 2023.|
| 8 | FRME | FIRST MERCHANTS CORP (1208559) | FIRST MERCHANTS BANK (17147) | [bank](https://www.ffiec.gov/npw/Institution/Profile/17147) · [holder](https://www.ffiec.gov/npw/Institution/Profile/1208559) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/4365) | ✅ | |
| 9 | GS | GOLDMAN SACHS GROUP INC (2380443) | GOLDMAN SACHS TRUST COMPANY, NATIONAL ASSOCIATION, THE (3066025) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3066025) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2380443) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/57337) | ✅ | |
| 10 | GSBC | GREAT SOUTHERN BANCORP (2339133) | GREAT SOUTHERN BANK (572374) | [bank](https://www.ffiec.gov/npw/Institution/Profile/572374) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2339133) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/29546) | ✅ | |
| 11 | LC | LENDINGCLUB CORP (4738879) | LENDINGCLUB BANK, NATIONAL ASSOCIATION (264772) | [bank](https://www.ffiec.gov/npw/Institution/Profile/264772) · [holder](https://www.ffiec.gov/npw/Institution/Profile/4738879) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/32551) | ✅ | Stock ticker changed to HAPN in 2026|
| 12 | MBIN | MERCHANTS BANCORP (3530786) | FARMERS-MERCHANTS BANK OF ILLINOIS (948036) | [bank](https://www.ffiec.gov/npw/Institution/Profile/948036) · [holder](https://www.ffiec.gov/npw/Institution/Profile/3530786) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/11329) | ✅ | Merged or acquired on January 26, 2024|
| 13 | NFBK | NORTHFIELD BANCORP INC (3132863) | NORTHFIELD BANK (28013) | [bank](https://www.ffiec.gov/npw/Institution/Profile/28013) · [holder](https://www.ffiec.gov/npw/Institution/Profile/3132863) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/28710) | ✅ | Merged or acquired on July 20, 2026. |
| 14 | QCRH | QCR HOLDINGS INC (2125813) | GUARANTY BANK (3804535) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3804535) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2125813) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/58892) | ✅ | |
| 15 | RJF | RAYMOND JAMES FINANCIAL INC (3815157) | RAYMOND JAMES TRUST, NATIONAL ASSOCIATION (2163477) | [bank](https://www.ffiec.gov/npw/Institution/Profile/2163477) · [holder](https://www.ffiec.gov/npw/Institution/Profile/3815157) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/33879) | ✅ | |
| 16 | RJF | RAYMOND JAMES FINANCIAL INC (3815157) | TRISTATE CAPITAL BANK (3475083) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3475083) · [holder](https://www.ffiec.gov/npw/Institution/Profile/3815157) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/58457) | ✅ | |
| 17 | SFBS | SERVISFIRST BANCSHARES INC (3635319) | SERVISFIRST BANK (3348888) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3348888) · [holder](https://www.ffiec.gov/npw/Institution/Profile/3635319) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/57993) | ✅ | |
| 18 | UNTY | UNITY BANCORP INC (2181426) | UNITY BANK (1890525) | [bank](https://www.ffiec.gov/npw/Institution/Profile/1890525) · [holder](https://www.ffiec.gov/npw/Institution/Profile/2181426) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/33503) | ✅ | |
| 19 | USCB | USCB FINANCIAL HOLDINGS INC (5681262) | U.S. CENTURY BANK (3146150) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3146150) · [holder](https://www.ffiec.gov/npw/Institution/Profile/5681262) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/57369) | ✅ | |
| 20 | VBTX | VERITEX HOLDINGS INC (4105266) | VERITEX COMMUNITY BANK (3221468) | [bank](https://www.ffiec.gov/npw/Institution/Profile/3221468) · [holder](https://www.ffiec.gov/npw/Institution/Profile/4105266) · [FDIC](https://banks.data.fdic.gov/bankfind-suite/bankfind/details/57665) | ✅ | Merged or acquired on October 20, 2025. |

## Result

**20 of 20** links confirmed on NIC as of 12/31/2022. No row fails, so nothing in the link table changes.

The notes record events **after** 12/31/2022, none of which affects a link as of that date:
- **Closed or merged later:** FRC (closed May 1, 2023), MBIN's Farmers-Merchants Bank (merged 2024), VBTX (2025) and NFBK (2026). Each was active on 12/31/2022. FRC stays in the main regression under the failed-in-window rule (`DECISIONS.md`): it failed after the event window.
- **Ticker change:** LendingClub's ticker changed in 2026. The pipeline matches companies by CRSP PERMCO/PERMNO, never by ticker (`DECISIONS.md`), so a later ticker change can't break the match.

**Checked by:** Lucas Koranda, 11-30-2026.
