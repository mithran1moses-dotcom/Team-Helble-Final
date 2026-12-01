"""Bank fragility dashboard (Team Helble, Seed 6).

Run from the repo root:   streamlit run app.py

Reads ONLY from outputs/, so every number on screen traces to a file there.
Rebuild those files with the pipeline in code/ (see README.md) before presenting.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

OUT = Path(__file__).resolve().parent / "outputs"

st.set_page_config(page_title="Bank fragility: SVB and who's next", layout="wide")

# Load the output files the dashboard needs. The "today" screen is code/05c's
# outputs/today_screen.csv: the latest call reports for the sample's banks that still file.
sample = pd.read_csv(OUT / "analysis_sample.csv")
latest = pd.read_csv(OUT / "today_screen.csv")
counts = pd.read_csv(OUT / "v1_universe_counts.csv")
regression = pd.read_csv(OUT / "regression_main.csv")
# Step 1 is the starting universe, so its "dropped" cell is empty in the file.
# Show it as a blank (not "None") and the other steps as whole numbers.
counts["dropped"] = counts["dropped"].apply(lambda n: "" if pd.isna(n) else f"{n:.0f}")
scatter_png = OUT / "figures" / "scatter_loss_vs_car.png"

st.title("Bank fragility: SVB, and who's next")
st.caption(f"Team Helble · Fin 331 final project · full sample: {len(sample)} listed bank "
           f"holding companies with a CAR, {int(sample['in_main_spec'].sum())} in the main regression")

# Every bank in the sample has a CRSP CAR. If a rebuild ever leaves one blank, say so loudly.
missing_car = sample.loc[sample["car_0_2"].isna(), "ticker"].tolist()
if missing_car:
    st.error(f"Missing car_0_2 for {', '.join(missing_car)}: rerun the pipeline (python run_all.py).")

intro, method, analysis, screen = st.tabs(
    ["Introduction", "Methodology", "Analysis", "Interactive fragility screen"])

# ---------------------------------------------------------------- Introduction
with intro:
    st.header("The question")
    st.write(
        "When Silicon Valley Bank failed on March 10, 2023, did listed banks with more "
        "**uninsured deposits** and larger **unrealized securities losses** suffer worse stock "
        "returns? And, using the same measures, which banks look most fragile?")
    st.write("**Who would use this:** bank supervisors (screening) and bank investors (risk screening).")

    # Headline numbers, straight from outputs/analysis_sample.csv.
    svb = sample[sample["ticker"] == "SIVB"].iloc[0]
    others = sample[sample["ticker"] != "SIVB"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Banks in the sample (with a CAR)", len(sample))
    c2.metric("SVB uninsured deposit share", f"{svb['uninsured_dep_share']:.0%}",
              f"others: median {others['uninsured_dep_share'].median():.0%}", delta_color="off")
    c3.metric("SVB losses / adjusted equity", f"{svb['unreal_loss_to_adj_equity']:.0%}",
              f"others: median {others['unreal_loss_to_adj_equity'].median():.0%}", delta_color="off")
    st.caption("Source: outputs/analysis_sample.csv (call reports as of 12/31/2022).")

# ---------------------------------------------------------------- Methodology
with method:
    st.header("Data")
    st.markdown(
        "- **Bank balance sheets:** FFIEC Call Reports for **12/31/2022**, the last quarter before "
        "SVB failed (no look-ahead).\n"
        "- **Which banks belong to which company:** NY Fed CRSP-FRB link file and the FDIC's "
        "holding-company records (12/31/2022). Each holding company's bank subsidiaries are "
        "**summed first**, then the ratios are computed.\n"
        "- **Sample:** every listed bank holding company that passes filters fixed in advance "
        "(DECISIONS.md): a link on 12/31/2022, a call report, assets of $1bn or more, a trade on "
        "Mar 8, 2023, and 200+ trading days in 2022.\n"
        "- **Stock returns:** CRSP daily stock file via WRDS for every bank and SPY "
        "(returns include dividends; delisting returns included where they apply). Banks are matched "
        "by CRSP PERMNO, not ticker, so banks that later failed or merged are included. "
        "Rebuilding needs a WRDS login; raw CRSP data is licensed and not shared.")

    st.header("Measures")
    st.markdown(
        "- **Uninsured deposit share** = estimated uninsured deposits / domestic deposits.\n"
        "- **Unrealized losses / adjusted equity (main)** = (HTM loss + AFS loss) / "
        "(total equity + AFS loss). AFS losses are already subtracted from book equity, so we "
        "add them back (Jiang, Matvos, Piskorski & Seru, 2023).\n"
        "- **HTM loss / equity (robustness)** = held-to-maturity loss / total equity.")

    st.header("Event study")
    st.markdown(
        "- **Market model:** each bank's daily return regressed on SPY's over calendar 2022.\n"
        "- **Abnormal return** = actual return − predicted return.\n"
        "- **CAR (days 0 to +2)** = sum of abnormal returns on Mar 9, 10 and 13, 2023. The window "
        "ends before the Credit Suisse shock on Mar 15.\n"
        "- SVB stopped trading after Mar 9 and Signature Bank after Mar 10, so their CARs cover "
        "fewer days. Days with only a quote and no trade are left out.")

    st.header("Regression")
    st.latex(r"CAR_i = a + b_1\,\text{uninsured share}_i + b_2\,\text{loss ratio}_i "
             r"+ b_3\,\log(\text{total assets}_i) + e_i")
    st.write("Heteroskedasticity-robust (HC3) standard errors with t-based p-values. Banks that "
             "failed inside the event window (SVB, Signature) are left out: their collapse is the "
             "shock, not a reaction to it. The version with them is kept as a robustness check.")

# ---------------------------------------------------------------- Analysis
with analysis:
    st.header("Regression results")
    n_obs = int(regression["n_obs"].iloc[0])
    st.write(f"{n_obs} banks. R² = {regression['r_squared'].iloc[0]:.2f}.")
    st.dataframe(regression[["term", "coef", "robust_se", "t_stat", "p_value"]].round(4),
                 hide_index=True, width="content")
    st.dataframe(counts.rename(columns={"step": "Sample step", "entities": "Holding companies",
                                        "dropped": "Dropped"}), hide_index=True, width="content")
    st.caption("Sources: outputs/regression_main.csv (failed banks excluded; HC3, t p-values); "
               "outputs/v1_universe_counts.csv")

    # Magnitudes: CAR change for a one-standard-deviation change in each measure.
    st.subheader("How big are the effects?")
    magnitudes = pd.read_csv(OUT / "regression_main_magnitudes.csv")
    shown_mag = magnitudes[["term", "sd_in_sample", "car_change_per_1sd",
                            "ci95_low_per_1sd", "ci95_high_per_1sd"]].rename(columns={
        "term": "Measure", "sd_in_sample": "1 SD", "car_change_per_1sd": "CAR change per 1 SD",
        "ci95_low_per_1sd": "95% CI low", "ci95_high_per_1sd": "95% CI high"})
    st.dataframe(shown_mag.round(3), hide_index=True, width="content")
    st.caption("CAR change in return units (0.01 = 1 percentage point), with 95% intervals. "
               "Source: outputs/regression_main_magnitudes.csv")

    st.subheader("Robustness: failed banks (SVB, Signature) put back in")
    with_failed = pd.read_csv(OUT / "regression_with_failed.csv")
    st.dataframe(with_failed[["term", "coef", "robust_se", "t_stat", "p_value"]].round(4),
                 hide_index=True, width="content")
    st.caption(f"{int(with_failed['n_obs'].iloc[0])} banks. "
               "Source: outputs/regression_with_failed.csv")

    st.header("Securities losses vs. stock reaction")
    st.image(str(scatter_png), width="stretch")
    st.caption("Source: outputs/figures/scatter_loss_vs_car.png")

# ---------------------------------------------------------------- Fragility screen
with screen:
    st.header("Interactive fragility screen")

    # Pick the quarter. "Today" = the latest call reports; the event quarter
    # (12/31/2022) also shows each bank's CAR. The report date is read from the
    # file's report_period column (e.g. 09302026 -> 09/30/2026).
    def report_date(df):
        period = str(df["report_period"].iloc[0]).zfill(8)  # read as a number: put back the leading 0
        return f"{period[:2]}/{period[2:4]}/{period[4:]}"
    latest_label = f"Today: latest call reports ({report_date(latest)})"
    event_label = f"Before SVB failed ({report_date(sample)}), with CAR"
    quarter = st.radio("Quarter", [latest_label, event_label], horizontal=True)
    if quarter == latest_label:
        data, source = latest, "outputs/today_screen.csv"
        st.write(f"Fragility measures from the **{report_date(latest)}** call reports.")
        st.caption(f"{len(latest)} of the {len(sample)} sample holding companies still file; the other "
                   f"{len(sample) - len(latest)} failed, merged or delisted since 2023 (e.g. SVB, Signature, "
                   "First Republic; Comerica merged into Fifth Third in Feb 2026). Banks are linked to "
                   "holding companies as of 12/31/2022; subsidiaries added since are not captured.")
    else:
        data, source = sample, "outputs/analysis_sample.csv"
        st.write(f"Fragility measures from the **{report_date(sample)}** call reports, "
                 "the last before SVB failed, next to each bank's stock reaction.")

    # Filters: minimum uninsured share and minimum loss ratio.
    col1, col2 = st.columns(2)
    min_uninsured = col1.slider("Minimum uninsured deposit share", 0.0, 1.0, 0.0, 0.05)
    min_loss = col2.slider("Minimum losses / adjusted equity", 0.0, 1.0, 0.0, 0.05)

    # Sorting: pick a column and a direction.
    columns = {
        "Uninsured deposit share": "uninsured_dep_share",
        "Losses / adjusted equity": "unreal_loss_to_adj_equity",
        "HTM loss / equity": "htm_loss_to_equity",
        "Total assets ($ thousands)": "total_assets",
    }
    if quarter == event_label:
        columns["CAR, days 0 to +2"] = "car_0_2"  # CARs exist only for the event
    col3, col4 = st.columns(2)
    sort_label = col3.selectbox("Sort by", list(columns))
    descending = col4.radio("Order", ["Highest first", "Lowest first"], horizontal=True) == "Highest first"

    # Apply the filters and the sort, then show the table.
    shown = data[(data["uninsured_dep_share"] >= min_uninsured)
                 & (data["unreal_loss_to_adj_equity"] >= min_loss)]
    shown = shown.sort_values(columns[sort_label], ascending=not descending)
    table = shown[["ticker", "bhc_name"] + list(columns.values())].rename(
        columns={v: k for k, v in columns.items()} | {"ticker": "Ticker", "bhc_name": "Holding company"})
    st.write(f"{len(shown)} of {len(data)} banks match.")
    st.dataframe(table.round(3), hide_index=True, width="stretch")
    note = " SVB's and Signature's CARs cover fewer than 3 days." if quarter == event_label else ""
    st.caption(f"Source: {source}.{note}")
