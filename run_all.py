"""
run_all.py: rebuild every file in outputs/ from the raw inputs, in order (v1 full sample).

    python run_all.py              rebuild outputs from the inputs already on disk
    python run_all.py --download   first re-download every input a script can fetch:
                                   FFIEC call reports, the NY Fed link file, FDIC holding
                                   companies, and CRSP returns from WRDS (asks for your
                                   WRDS username and password).

Inputs (see each folder's README):
    inputs/call_reports/2022Q4/, 2026Q3/   FFIEC call reports: code/00 (scripted)
    inputs/links/raw/                      NY Fed link file (code/01a) and FDIC holders (code/01c)
    inputs/prices/crsp/v1_*.csv            CRSP daily returns for the v1 sample and SPY: code/03b
                                           (needs a WRDS login; the files are git-ignored under the license)

Why --download is off by default: the CRSP pull needs a WRDS login.

Kept from v0 (12 banks), not rerun here: code/01b (hand-checked link table, needs the
manual NIC download), code/03 and 04 (outputs/car_0_2.csv, whose 12 CARs code/04b
reproduces exactly).
"""

import subprocess
import sys

# Each step is one script plus its arguments, in the order the pipeline needs.
DOWNLOAD_STEPS = [
    ["code/00_download_call_reports.py", "2022Q4", "12/31/2022"],  # event quarter
    ["code/00_download_call_reports.py", "2026Q3", "09/30/2026"],  # latest quarter ("today" screen)
    ["code/01a_download_nyfed_link.py"],                           # NY Fed CRSP-FRB link file
    ["code/01c_download_fdic_holders.py"],                         # FDIC holding company of every bank
]
CRSP_STEPS = [
    ["code/03b_download_crsp_v1.py"],                              # CRSP via WRDS (login), needs 02b's frame
]
TEST_STEPS = [
    # Check the code on fake data with hand-computed answers before using real data.
    ["dev/make_fake_call_reports.py"],
    ["code/02_build_bank_measures.py", "FAKE", "12312022"],
    ["dev/check_fake_bhc_measures.py"],
    ["dev/make_fake_crsp_v1.py"],
    ["code/04b_event_study_v1.py", "FAKE"],
    ["dev/check_fake_car_v1.py"],
]
BUILD_STEPS = [
    ["code/02_build_bank_measures.py", "2022Q4", "12312022"],        # every bank's measures (+ v0 holding companies)
    ["code/02_build_bank_measures.py", "2026Q3", "09302026"],        # latest quarter, v0 holding companies
    ["code/01d_build_link_table_v1.py"],                             # v1 universe and links (filters 1-2)
    ["code/02_build_bank_measures.py", "2022Q4", "12312022", "v1"],  # v1 holding companies, 12/31/2022
    ["code/02_build_bank_measures.py", "2026Q3", "09302026", "v1"],  # v1 holding companies, latest quarter
    ["code/02b_v1_sample_frame.py"],                                 # filter 3: assets >= $1bn
]
AFTER_CRSP_STEPS = [
    ["code/04b_event_study_v1.py"],                            # filters 4-5 and car_0_2 for every company
    ["code/05_build_analysis_sample.py"],                      # merge -> analysis_sample.csv, filter counts
    ["code/05b_asfiled_uninsured.py"],                         # 10-K (as-filed) vs current uninsured deposits
    ["code/05c_today_screen.py"],                              # dashboard's "today" screen (09/30/2026)
    ["code/06_regression.py"],                                 # main regression, magnitudes, scatter
    ["code/06b_robustness_drop_zion.py"],                      # robustness: main spec without ZION
    ["code/06c_robustness_with_failed.py"],                    # robustness: failed banks put back
    ["code/06d_robustness_not_resubmitted.py"],                # robustness: only reports not resubmitted after day 0
    ["code/06e_robustness_asfiled_uninsured.py"],              # robustness: as-filed uninsured share
    ["code/07_build_presentation.py"],                         # slides from outputs/ -> Team-Helble-Final-Presentation.pptx
]

download = "--download" in sys.argv
steps = ((DOWNLOAD_STEPS if download else []) + TEST_STEPS + BUILD_STEPS
         + (CRSP_STEPS if download else []) + AFTER_CRSP_STEPS)

# Run each step with the same Python as this script. check=True stops at the
# first failure, so a broken step never feeds stale files to the next one.
for step in steps:
    print(f"\n=== {' '.join(step)} ===", flush=True)
    subprocess.run([sys.executable, *step], check=True)

print("\nAll steps finished. Outputs are in outputs/.")
