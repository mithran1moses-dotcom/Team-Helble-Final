"""
07_build_presentation.py

Builds the class presentation, Team-Helble-Final-Presentation.pptx, from the
files in outputs/. Every number on a slide is read from outputs/ (or, for the
resubmission counts, audits/amendments_check_summary.csv), so rerunning this
script after the v1 full-sample run refreshes every slide.

Based on the teammate draft uploaded on 2026-11-29 (same story, same 8 slides),
with a light color palette, real numbers in place of the placeholders, a native
(editable) scatter chart, and speaker notes on each slide.

Inputs : outputs/analysis_sample.csv, regression_main.csv, regression_with_failed.csv,
         regression_asfiled_uninsured.csv, regression_main_magnitudes.csv,
         asfiled_uninsured_comparison.csv, bhc_measures_2026Q3.csv, v1_universe_counts.csv
         audits/amendments_check_summary.csv
Output : Team-Helble-Final-Presentation.pptx   (repo root)

Run from the repo root:   python code/07_build_presentation.py
"""

from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_AXIS_CROSSES, XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
DECK = ROOT / "Team-Helble-Final-Presentation.pptx"
DASHBOARD = "team-helble-final.streamlit.app"
LATEST = "2026Q3"  # same quarter the dashboard's fragility screen uses (app.py)

# Palette: white background, deep teal for structure, orange only for SVB and warnings.
INK, TEAL, TINT, ORANGE, MUTED, WHITE = "1B2B34", "0B5563", "E6F0F1", "D9662B", "5F6F76", "FFFFFF"
HEAD, BODY = "Georgia", "Arial"

# ---------------------------------------------------------------- numbers from outputs/
sample = pd.read_csv(OUT / "analysis_sample.csv")
main = pd.read_csv(OUT / "regression_main.csv").set_index("term")
with_failed = pd.read_csv(OUT / "regression_with_failed.csv").set_index("term")
asfiled_reg = pd.read_csv(OUT / "regression_asfiled_uninsured.csv").set_index("term")
mag = pd.read_csv(OUT / "regression_main_magnitudes.csv").set_index("term")
asfiled = pd.read_csv(OUT / "asfiled_uninsured_comparison.csv").set_index("ticker")
today = pd.read_csv(OUT / f"bhc_measures_{LATEST}.csv")
counts = pd.read_csv(OUT / "v1_universe_counts.csv")
resub = pd.read_csv(ROOT / "audits" / "amendments_check_summary.csv").set_index("group")

svb = sample.set_index("ticker").loc["SIVB"]
others = sample[sample["ticker"] != "SIVB"]
n_main = int(main["n_obs"].iloc[0])
n_resub = int(sample["resubmitted_after_event"].sum())
big_share = resub.loc["all filers with assets >= $1B", "share_after_event"]


def pct(x, digits=0):
    """0.939 -> '94%'."""
    return f"{x * 100:.{digits}f}%"


def coef(table, term):
    """Coefficient with its p-value, for the results table."""
    return f"{table.loc[term, 'coef']:+.2f}  (p = {table.loc[term, 'p_value']:.2f})"


# ---------------------------------------------------------------- drawing helpers
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def rgb(hex_color):
    return RGBColor.from_string(hex_color)


def text(slide, x, y, w, h, paragraphs, size=16, color=INK, font=BODY, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    """A text box. paragraphs: a string, or a list of strings / (text, options) pairs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap, tf.vertical_anchor = True, anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate([paragraphs] if isinstance(paragraphs, str) else paragraphs):
        content, opts = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("space_after", 6))
        run = p.add_run()
        run.text = content
        f = run.font
        f.name, f.size = opts.get("font", font), Pt(opts.get("size", size))
        f.bold, f.italic = opts.get("bold", bold), opts.get("italic", italic)
        f.color.rgb = rgb(opts.get("color", color))
    return box


def box(slide, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    """A filled shape with no outline."""
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def badge(slide, x, y, label, fill=TEAL, d=0.55):
    """The deck's motif: a numbered circle."""
    c = box(slide, x, y, d, d, fill, MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = BODY, Pt(16), True, rgb(WHITE)


def new_slide(number, kicker, title, source, notes):
    """A content slide: small kicker, title at the same place on every slide, source and number at the bottom."""
    s = prs.slides.add_slide(BLANK)
    text(s, 0.6, 0.45, 12.1, 0.3, kicker.upper(), size=12, color=TEAL, bold=True)
    text(s, 0.6, 0.8, 12.1, 0.9, title, size=32, font=HEAD, color=INK)
    text(s, 0.6, 7.0, 10.5, 0.3, f"Source: {source}", size=10, color=MUTED)
    text(s, 11.9, 7.0, 0.8, 0.3, str(number), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = notes
    return s


def table(slide, x, y, w, rows, col_w, header_fill=TEAL, size=14, highlight_row=None):
    """A simple table: first row is the header. highlight_row is tinted orange (SVB)."""
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.45 * len(rows)))
    t = shape.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = t.cell(i, j)
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = rgb(header_fill)
            elif i == highlight_row:
                cell.fill.fore_color.rgb = rgb("FBE9DF")
            else:
                cell.fill.fore_color.rgb = rgb(WHITE if i % 2 else TINT)
            cell.margin_left = cell.margin_right = Inches(0.1)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            r = p.add_run()
            r.text = str(value)
            r.font.name, r.font.size = BODY, Pt(size)
            r.font.bold = i == 0 or (i == highlight_row and j == 0)
            r.font.color.rgb = rgb(WHITE if i == 0 else INK)
    return t


# ---------------------------------------------------------------- 1. title
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 5.6, 7.5, TEAL, MSO_SHAPE.RECTANGLE)
text(s, 0.6, 0.7, 4.6, 0.4, "TEAM HELBLE  ·  FIN 331  ·  SEED 6", size=12, color="CFE3E6", bold=True)
text(s, 0.6, 2.1, 4.6, 2.4, ["Bank Fragility:", "SVB, and", "Who's Next"], size=40, font=HEAD, color=WHITE)
text(s, 0.6, 6.4, 4.6, 0.6, f"Live dashboard: {DASHBOARD}", size=14, color="CFE3E6")
text(s, 6.3, 2.0, 6.4, 2.2, [
    ("The question", {"size": 14, "bold": True, "color": TEAL}),
    ("When SVB failed in March 2023, did listed banks with more uninsured deposits "
     "and larger unrealized securities losses fall more?", {"size": 22, "font": HEAD}),
    ("And using the same measures, which banks look most fragile today?", {"size": 22, "font": HEAD}),
])
text(s, 6.3, 5.2, 6.4, 1.3, [
    ("Marc Chammas  ·  Mithran Moses", {"size": 16, "space_after": 2}),
    ("Lucas Koranda  ·  Riley Stone", {"size": 16}),
    ("Event study (CAR) and cross-section, U.S. listed bank holding companies", {"size": 14, "color": MUTED}),
])
s.notes_slide.notes_text_frame.text = (
    "Open with the question. SVB is the obvious case; the project asks whether the market punished "
    "other banks that looked like SVB on paper, and which banks look like that now. Mention the live "
    "dashboard: we will demo it on slide 7.")

# ---------------------------------------------------------------- 2. SVB benchmark
s = new_slide(2, "Silicon Valley Bank, 12/31/2022", "SVB had both vulnerabilities at once",
              "outputs/analysis_sample.csv (12/31/2022 call reports; CRSP returns)",
              "Two measures, both from the 12/31/2022 call report, the last one before the failure. "
              "Uninsured share: deposits above the FDIC limit, which can leave fast. Loss ratio: unrealized "
              "losses on held-to-maturity plus available-for-sale securities, divided by equity plus the "
              "AFS losses already deducted from it (Jiang, Matvos, Piskorski and Seru 2023). SVB is far "
              "out on both. Its CAR covers only Mar 9: it never traded again.")
cards = [
    ("Uninsured deposit share", pct(svb["uninsured_dep_share"]), pct(others["uninsured_dep_share"].median()),
     "Deposits above the $250K FDIC limit can run within hours."),
    ("Securities losses / adjusted equity", pct(svb["unreal_loss_to_adj_equity"]),
     pct(others["unreal_loss_to_adj_equity"].median()),
     "Selling the bonds to pay depositors turns paper losses into real ones."),
    ("Stock reaction, Mar 9-13, 2023 (CAR)", pct(svb["car_0_2"]), pct(others["car_0_2"].median()),
     "SVB's covers Mar 9 only; trading halted the next morning."),
]
for i, (label, value, median, why) in enumerate(cards):
    x = 0.6 + i * 4.15
    box(s, x, 2.0, 3.85, 3.9, TINT)
    text(s, x + 0.3, 2.25, 3.3, 0.6, label, size=15, bold=True, color=TEAL)
    text(s, x + 0.3, 2.85, 3.3, 1.2, value, size=60, font=HEAD, color=ORANGE)
    text(s, x + 0.3, 4.1, 3.3, 0.4, f"Other 11 banks, median: {median}", size=14, color=INK, bold=True)
    text(s, x + 0.3, 4.6, 3.3, 1.1, why, size=14, color=MUTED)
text(s, 0.6, 6.2, 12.1, 0.5, "Did banks that looked like SVB fall more, and which ones look like it today?",
     size=20, font=HEAD, italic=True, color=TEAL)

# ---------------------------------------------------------------- 3. method
s = new_slide(3, "Method", "From call reports to a cross-section of stock reactions",
              "code/02, 03, 04, 06; DECISIONS.md", (
                  "Walk left to right. 1: call reports are filed by banks, but the stock belongs to the holding "
                  "company, so we sum each holding company's banks before taking ratios. 2: we match to CRSP by "
                  "PERMCO and PERMNO, never by ticker, so failed and merged banks stay in. 3: market model "
                  "estimated on 2022 only; day 0 is Mar 9, the window ends before Credit Suisse on Mar 15. "
                  "4: banks that failed inside the window are left out of the main regression; they are the "
                  "shock, not a reaction to it."))
steps = [
    ("Call reports", "FFIEC, 12/31/2022. Each holding company's banks summed first, then the ratios."),
    ("Link to stock", "NY Fed link file to CRSP PERMCO and PERMNO. Never by ticker: failed banks stay in."),
    ("Event study", "Market model vs. SPY on 2022. CAR over Mar 9, 10, 13, 2023 (days 0 to +2)."),
    ("Regression", "CAR on uninsured share, loss ratio and log assets. Robust (HC3) errors. Failed banks out."),
]
for i, (head, body) in enumerate(steps):
    x = 0.6 + i * 3.1
    badge(s, x, 2.1, str(i + 1))
    if i < 3:
        box(s, x + 0.75, 2.27, 2.1, 0.2, "C9DCDF", MSO_SHAPE.RIGHT_ARROW)
    text(s, x, 2.9, 2.8, 0.45, head, size=20, bold=True, font=HEAD, color=INK)
    text(s, x, 3.45, 2.8, 1.8, body, size=15, color=INK)
box(s, 0.6, 5.35, 12.1, 1.3, TINT)
text(s, 0.9, 5.5, 11.5, 1.1, [
    ("Loss ratio = (HTM loss + AFS loss) / (total equity + AFS loss)", {"size": 18, "font": HEAD, "color": TEAL}),
    ("AFS losses are already deducted from book equity, so they are added back to avoid counting them twice.",
     {"size": 14, "color": MUTED}),
])

# ---------------------------------------------------------------- 4. scatter
s = new_slide(4, "What the data show", "Similar balance sheets, very different reactions",
              "outputs/analysis_sample.csv (12/31/2022 measures; CAR Mar 9-13, 2023)", (
                  "Each dot is a bank holding company. Higher losses do not line up neatly with worse returns. "
                  "JPM and WAL make the point: almost the same ratios, but WAL lost three-quarters of its value "
                  "in excess of the market and JPM barely moved. Something the two measures miss, like size, "
                  "depositor mix or being seen as the next SVB, matters a lot. SVB is shown in orange but is "
                  "not in the regression."))
chart_data = XyChartData()
kept = sample[~sample["failed_in_window"]]
series_kept = chart_data.add_series(f"In the regression ({len(kept)} banks)")
for r in kept.itertuples():
    series_kept.add_data_point(r.unreal_loss_to_adj_equity, r.car_0_2)
series_svb = chart_data.add_series("SVB (failed; not in the regression)")
series_svb.add_data_point(svb["unreal_loss_to_adj_equity"], svb["car_0_2"])
gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(0.5), Inches(1.75), Inches(8.2), Inches(5.1), chart_data)
chart = gf.chart
chart.has_legend, chart.legend.position, chart.legend.include_in_layout = True, XL_LEGEND_POSITION.BOTTOM, False
chart.legend.font.size, chart.legend.font.name = Pt(12), BODY
for series, color, labels in [(chart.plots[0].series[0], TEAL, list(kept["ticker"])),
                              (chart.plots[0].series[1], ORANGE, ["SIVB"])]:
    series.format.line.fill.background()
    series.marker.style, series.marker.size = XL_MARKER_STYLE.CIRCLE, 11
    series.marker.format.fill.solid()
    series.marker.format.fill.fore_color.rgb = rgb(color)
    series.marker.format.line.fill.background()
    for k, label in enumerate(labels):
        dl = series.points[k].data_label
        dl.position = XL_LABEL_POSITION.LEFT if label == "FITB" else XL_LABEL_POSITION.RIGHT
        dl.text_frame.text = label
        dl.text_frame.paragraphs[0].runs[0].font.size = Pt(11)
        dl.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(INK)
for axis, title in [(chart.category_axis, "Securities losses / adjusted equity"),
                    (chart.value_axis, "CAR, Mar 9-13, 2023")]:
    axis.tick_labels.number_format, axis.tick_labels.number_format_is_linked = "0%", False
    axis.tick_labels.font.size, axis.tick_labels.font.color.rgb = Pt(12), rgb(MUTED)
    axis.has_title = True
    axis.axis_title.text_frame.text = title
    axis.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    axis.axis_title.text_frame.paragraphs[0].runs[0].font.color.rgb = rgb(MUTED)
    axis.format.line.color.rgb = rgb("C9D3D6")
chart.value_axis.crosses = XL_AXIS_CROSSES.MINIMUM   # x axis along the bottom, not at 0
chart.value_axis.maximum_scale = 0.0
chart.category_axis.minimum_scale, chart.category_axis.maximum_scale = 0.0, 1.0
chart.value_axis.has_major_gridlines = True
chart.value_axis.major_gridlines.format.line.color.rgb = rgb("E3E8EA")
chart.category_axis.has_major_gridlines = False
by = sample.set_index("ticker")
box(s, 9.0, 1.9, 3.75, 4.8, TINT)
text(s, 9.3, 2.1, 3.2, 0.4, "JPM vs. WAL", size=18, bold=True, font=HEAD, color=TEAL)
for k, t in enumerate(["JPM", "WAL"]):
    y = 2.7 + k * 1.75
    text(s, 9.3, y, 3.2, 1.6, [
        (f"{t}:  CAR {pct(by.loc[t, 'car_0_2'])}", {"size": 22, "font": HEAD,
                                                 "color": ORANGE if by.loc[t, "car_0_2"] < -0.5 else INK}),
        (f"Uninsured {pct(by.loc[t, 'uninsured_dep_share'])}  ·  losses {pct(by.loc[t, 'unreal_loss_to_adj_equity'])}",
         {"size": 14, "color": MUTED}),
    ])
text(s, 9.3, 6.1, 3.2, 0.5, "Same ratios, very different fates.", size=14, italic=True, color=INK)

# ---------------------------------------------------------------- 5. results
s = new_slide(5, "Regression results", f"At {n_main} banks, only size reliably predicts the reaction",
              "outputs/regression_main.csv, regression_with_failed.csv, regression_asfiled_uninsured.csv, "
              "regression_main_magnitudes.csv", (
                  "Column 1 is the main specification. Neither fragility measure is distinguishable from zero; "
                  "larger banks fell less. Column 2 puts SVB back: with SVB the loss-ratio slope turns "
                  "negative, which is why failed banks are out of the main spec. Column 3 uses uninsured "
                  "deposits as first reported in the Feb 2023 10-Ks. The box on the right translates the "
                  "slopes into CAR points per standard deviation: the intervals are wide, so with this "
                  "sample we cannot rule out large effects either way. The full sample is the fix."))
rows = [["", f"Main: failed out ({n_main})", f"With SVB ({int(with_failed['n_obs'].iloc[0])})",
         f"As-filed ({int(asfiled_reg['n_obs'].iloc[0])})"]]
for term, label in [("uninsured_dep_share", "Uninsured share"), ("unreal_loss_to_adj_equity", "Loss ratio"),
                    ("log_total_assets", "Log total assets")]:
    rows.append([label, coef(main, term), coef(with_failed, term), coef(asfiled_reg, term)])
rows.append(["R²", f"{main['r_squared'].iloc[0]:.2f}", f"{with_failed['r_squared'].iloc[0]:.2f}",
             f"{asfiled_reg['r_squared'].iloc[0]:.2f}"])
table(s, 0.6, 2.0, 8.3, rows, [2.0, 2.1, 2.1, 2.1], size=14)
text(s, 0.6, 4.55, 8.3, 0.9, "Dependent variable: CAR, Mar 9-13, 2023. HC3 robust standard errors, t-based "
     "p-values. As-filed: uninsured deposits from each bank's 10-K filed Feb 2023, where comparable.",
     size=12, color=MUTED)
box(s, 9.25, 2.0, 3.5, 4.6, TINT)
text(s, 9.5, 2.2, 3.0, 0.4, "Per 1 standard deviation", size=16, bold=True, color=TEAL)
for k, (term, label) in enumerate([("log_total_assets", "Size"), ("uninsured_dep_share", "Uninsured share"),
                                   ("unreal_loss_to_adj_equity", "Loss ratio")]):
    y = 2.75 + k * 1.25
    m = mag.loc[term]
    text(s, 9.5, y, 3.0, 1.2, [
        (f"{m['car_change_per_1sd'] * 100:+.1f} pts", {"size": 26, "font": HEAD, "color": TEAL if k == 0 else INK}),
        (f"{label}; 95% CI {m['ci95_low_per_1sd'] * 100:+.0f} to {m['ci95_high_per_1sd'] * 100:+.0f}",
         {"size": 13, "color": MUTED}),
    ])

# ---------------------------------------------------------------- 6. keeping it honest
fitb, key = asfiled.loc["FITB", "pct_diff"], asfiled.loc["KEY", "pct_diff"]
s = new_slide(6, "How we kept it honest", "Three checks that changed what we report",
              "audits/03 and 05 (instructor audits), audits/amendments_check.md, "
              "outputs/asfiled_uninsured_comparison.csv, specs_tried.md, DECISIONS.md", (
                  "1: SVB was in our first regression. The instructor audit pointed out it is the event itself, "
                  "with a one-day CAR, and it flipped the sign of the loss-ratio slope. Now failed banks are out "
                  "and reported separately. 2: our own check found that most of our banks resubmitted their "
                  "12/31/2022 call report after the event, after an FDIC letter about uninsured deposits. "
                  "We pulled the numbers as first published in the Feb 2023 10-Ks: two banks moved a lot. "
                  "3: every specification we ran is logged, and the full-sample filters were committed before "
                  "any full-sample data existed."))
checks = [
    ("Failed banks out", f"SVB is the shock, not a reaction to it, and its CAR covers one day. "
     f"With it, the loss-ratio slope flips sign ({with_failed.loc['unreal_loss_to_adj_equity', 'coef']:+.2f} "
     f"vs. {main.loc['unreal_loss_to_adj_equity', 'coef']:+.2f})."),
    ("Look-ahead in the data", f"{n_resub} of {len(sample)} holding companies resubmitted their 12/31/2022 call report "
     f"after the event ({pct(big_share)} of all banks over $1B). Versus the Feb 2023 10-Ks: "
     f"FITB {pct(fitb)} and KEY {pct(key)} higher today."),
    ("Rules fixed in advance", "Every regression run is logged in specs_tried.md. The full-sample "
     "filters were committed before any full-sample data existed. Two instructor audits reran the "
     "pipeline and got identical outputs."),
]
for i, (head, body) in enumerate(checks):
    x = 0.6 + i * 4.15
    box(s, x, 2.0, 3.85, 4.1, TINT)
    badge(s, x + 0.3, 2.3, str(i + 1))
    text(s, x + 0.3, 3.05, 3.3, 0.5, head, size=19, bold=True, font=HEAD, color=INK)
    text(s, x + 0.3, 3.7, 3.3, 2.8, body, size=15, color=INK)

# ---------------------------------------------------------------- 7. today
report_date = str(today["report_period"].iloc[0]).zfill(8)
report_date = f"{report_date[:2]}/{report_date[2:4]}/{report_date[4:]}"
top = today.sort_values("uninsured_dep_share", ascending=False).head(5)
s = new_slide(7, f"Live demo: {DASHBOARD}", f"Who looks like SVB today? ({report_date} call reports)",
              f"outputs/bhc_measures_{LATEST}.csv; SVB from outputs/analysis_sample.csv", (
                  "Switch to the dashboard here: Interactive fragility screen tab, which opens on the latest "
                  "call reports. The table is the top five by uninsured share. None is close to SVB on both "
                  "measures at once. Caveat: this screen covers the banks in our current sample; SVB failed and "
                  "Comerica merged into Fifth Third in February 2026, so neither appears."))
rows = [["Holding company", "Uninsured share", "Loss ratio"]]
for r in top.itertuples():
    rows.append([r.ticker, pct(r.uninsured_dep_share), pct(r.unreal_loss_to_adj_equity)])
rows.append(["SVB, 12/31/2022", pct(svb["uninsured_dep_share"]), pct(svb["unreal_loss_to_adj_equity"])])
table(s, 0.6, 2.0, 7.2, rows, [3.0, 2.1, 2.1], size=16, highlight_row=len(rows) - 1)
lead = top.iloc[0]
box(s, 8.3, 2.0, 4.45, 3.6, TINT)
text(s, 8.6, 2.25, 3.9, 4.0, [
    ("None is close on both", {"size": 20, "font": HEAD, "bold": True, "color": TEAL}),
    (f"The highest uninsured share today is {lead['ticker']} at {pct(lead['uninsured_dep_share'])}, "
     f"with losses of {pct(lead['unreal_loss_to_adj_equity'])} of adjusted equity.", {"size": 16}),
    (f"SVB had {pct(svb['uninsured_dep_share'])} and {pct(svb['unreal_loss_to_adj_equity'])}.", {"size": 16}),
    (f"Screen covers the {len(today)} holding companies in our current sample that still file. "
     "SVB failed; Comerica merged into Fifth Third (Feb 2026).", {"size": 13, "color": MUTED}),
])

# ---------------------------------------------------------------- 8. takeaway and next step
c = counts.set_index(counts["step"].str[:1])
s = new_slide(8, "Takeaway", "The ratios show who can run. They don't yet show who will.",
              "outputs/v1_universe_counts.csv; DECISIONS.md (\"v1 full sample\")", (
                  "Close on the main point: the fragility measures describe exposure, but at our current sample "
                  "size they do not predict who the market punished; size did. The fix is more banks: the full "
                  "sample is built through the call-report steps, and the returns come next. Then open for "
                  "questions, with the dashboard ready."))
text(s, 0.6, 2.0, 6.4, 3.6, [
    (f"With {n_main} large banks, the two fragility measures do not separate winners from losers; "
     "size does.", {"size": 20, "font": HEAD}),
    ("Exposure on paper is not the same as a run: depositor mix and being seen as \"the next SVB\" matter too.",
     {"size": 16, "color": MUTED}),
    ("Next: the full sample of listed banks, with the rules fixed in advance.", {"size": 16, "bold": True,
                                                                                  "color": TEAL}),
], size=18)
steps = [("Listed bank holding companies (NY Fed link, 12/31/2022)", int(c.loc["1", "entities"])),
         ("File a 12/31/2022 call report", int(c.loc["2", "entities"])),
         ("Total assets of $1 billion or more", int(c.loc["3", "entities"]))]
for k, (label, n) in enumerate(steps):
    y = 2.0 + k * 1.15
    box(s, 7.5 + k * 0.35, y, 5.25 - k * 0.35, 0.95, TEAL if k == 2 else TINT)
    text(s, 7.75 + k * 0.35, y + 0.12, 1.3, 0.7, str(n), size=28, font=HEAD,
         color=WHITE if k == 2 else TEAL, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 9.0 + k * 0.35, y + 0.12, 3.6 - k * 0.35, 0.7, label, size=14,
         color=WHITE if k == 2 else INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.5, 5.55, 5.25, 0.9, "Next filters, from CRSP: traded on Mar 8, 2023, and 200+ trading days in 2022. "
     "Failed banks are reported separately.", size=13, color=MUTED)
text(s, 0.6, 5.4, 6.6, 0.9, ["Questions?", ("Live demo: " + DASHBOARD, {"size": 16, "bold": False, "color": TEAL})],
     size=22, bold=True, font=HEAD, color=INK)

prs.save(DECK)
print(f"Wrote {DECK.relative_to(ROOT)} ({len(prs.slides)} slides)")
