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
         regression_main_magnitudes.csv, regression_not_resubmitted.csv, today_screen.csv,
         v1_universe_counts.csv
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
SCREEN_CUTOFF = 0.40  # slide 7: banks with both measures at or above this today (set both dashboard sliders to it)

# Palette: white background, deep teal for structure, orange only for SVB and warnings.
INK, TEAL, TINT, ORANGE, MUTED, WHITE = "1B2B34", "0B5563", "E6F0F1", "D9662B", "5F6F76", "FFFFFF"
HEAD, BODY = "Georgia", "Arial"

# ---------------------------------------------------------------- numbers from outputs/
sample = pd.read_csv(OUT / "analysis_sample.csv")
main = pd.read_csv(OUT / "regression_main.csv").set_index("term")
with_failed = pd.read_csv(OUT / "regression_with_failed.csv").set_index("term")
mag = pd.read_csv(OUT / "regression_main_magnitudes.csv").set_index("term")
today = pd.read_csv(OUT / "today_screen.csv")   # same file as the dashboard's screen
notres = pd.read_csv(OUT / "regression_not_resubmitted.csv").set_index("term")
counts = pd.read_csv(OUT / "v1_universe_counts.csv")
resub = pd.read_csv(ROOT / "audits" / "amendments_check_summary.csv").set_index("group")

svb = sample.set_index("ticker").loc["SIVB"]
others = sample[sample["in_main_spec"]]  # the banks in the main regression
n_main = int(main["n_obs"].iloc[0])
n_resub = int(sample["resubmitted_after_event"].sum())
big_share = resub.loc["all filers with assets >= $1B", "share_after_event"]

# The slide titles state these results. Stop if a rerun ever changes them, so a
# title can never contradict the numbers under it.
assert main.loc["uninsured_dep_share", "coef"] < 0 and main.loc["uninsured_dep_share", "p_value"] < 0.05
assert main.loc["unreal_loss_to_adj_equity", "p_value"] > 0.10
assert main.loc["log_total_assets", "coef"] < 0 and main.loc["log_total_assets", "p_value"] < 0.05


def pct(x, digits=0):
    """0.939 -> '94%'."""
    return f"{x * 100:.{digits}f}%"


def coef(table, term):
    """Coefficient with its p-value, for the results table."""
    return num(table.loc[term, "coef"], 3) + f"  (p = {table.loc[term, 'p_value']:.2f})"


def num(x, digits=2):
    """Signed number with a true minus sign, which never splits across lines."""
    return f"{x:+.{digits}f}".replace("-", "\u2212")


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
    text(s, x + 0.3, 4.1, 3.3, 0.4, f"Median of {len(others)} banks: {median}", size=14, color=INK, bold=True)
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
                  "Each dot is one of the listed bank holding companies. Most banks lost 7 to 15 percent more "
                  "than the market predicted; a handful lost far more. Higher securities losses do not line up "
                  "with worse returns. JPM and WAL make the point: almost the same ratios, but WAL lost "
                  "three-quarters of its value in excess of the market and JPM barely moved. SVB and Signature "
                  "are shown in orange; they failed inside the window, so they are not in the regression."))
chart_data = XyChartData()
kept = sample[sample["in_main_spec"]]
failed = sample[sample["failed_in_window"]]
LABELED = ["JPM", "WAL", "FRC"]  # labeled points: the JPM/WAL contrast and the largest drop
series_kept = chart_data.add_series(f"In the regression ({len(kept)} banks)")
for r in kept.itertuples():
    series_kept.add_data_point(r.unreal_loss_to_adj_equity, r.car_0_2)
series_failed = chart_data.add_series("Failed in the window (not in the regression)")
for r in failed.itertuples():
    series_failed.add_data_point(r.unreal_loss_to_adj_equity, r.car_0_2)
gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(0.5), Inches(1.75), Inches(8.2), Inches(5.1), chart_data)
chart = gf.chart
chart.has_legend, chart.legend.position, chart.legend.include_in_layout = True, XL_LEGEND_POSITION.BOTTOM, False
chart.legend.font.size, chart.legend.font.name = Pt(12), BODY
for series, color, labels, size in [
        (chart.plots[0].series[0], TEAL, [t if t in LABELED else "" for t in kept["ticker"]], 6),
        (chart.plots[0].series[1], ORANGE, list(failed["ticker"]), 10)]:
    series.format.line.fill.background()
    series.marker.style, series.marker.size = XL_MARKER_STYLE.CIRCLE, size
    series.marker.format.fill.solid()
    series.marker.format.fill.fore_color.rgb = rgb(color)
    series.marker.format.line.fill.background()
    for k, label in enumerate(labels):
        if not label:
            continue
        dl = series.points[k].data_label
        dl.position = XL_LABEL_POSITION.ABOVE if label == "JPM" else XL_LABEL_POSITION.RIGHT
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
chart.value_axis.maximum_scale = 0.1
chart.category_axis.minimum_scale, chart.category_axis.maximum_scale = 0.0, 1.5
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
s = new_slide(5, "Regression results", "Uninsured deposits predicted the drop; losses did not",
              "outputs/regression_main.csv, regression_with_failed.csv, regression_not_resubmitted.csv, "
              "regression_main_magnitudes.csv", (
                  "Column 1 is the main specification on the full sample. More uninsured deposits go with a "
                  "bigger drop, and the effect is statistically significant. The loss ratio has no effect at "
                  "all. Larger banks fell slightly more. Column 2 puts SVB and Signature back: the uninsured "
                  "slope gets steeper. Column 3 keeps only banks whose 12/31/2022 call report was never "
                  "resubmitted, so the numbers are exactly what the market saw: same signs, fewer banks. The "
                  "box translates the slopes into CAR points per standard deviation. The effects are real but "
                  "modest, and R-squared is low: most of the variation is something else."))
rows = [["", f"Main ({n_main})", f"With failed ({int(with_failed['n_obs'].iloc[0])})",
         f"Not resubmitted ({int(notres['n_obs'].iloc[0])})"]]
for term, label in [("uninsured_dep_share", "Uninsured share"), ("unreal_loss_to_adj_equity", "Loss ratio"),
                    ("log_total_assets", "Log total assets")]:
    rows.append([label, coef(main, term), coef(with_failed, term), coef(notres, term)])
rows.append(["R²", f"{main['r_squared'].iloc[0]:.2f}", f"{with_failed['r_squared'].iloc[0]:.2f}",
             f"{notres['r_squared'].iloc[0]:.2f}"])
table(s, 0.6, 2.0, 8.3, rows, [1.8, 2.0, 2.0, 2.5], size=14)
text(s, 0.6, 4.55, 8.3, 0.9, "Dependent variable: CAR, Mar 9-13, 2023. HC3 robust standard errors, t-based "
     "p-values. Not resubmitted: banks whose 12/31/2022 call report was never resubmitted after the event.",
     size=12, color=MUTED)
box(s, 9.25, 2.0, 3.5, 4.6, TINT)
text(s, 9.5, 2.2, 3.0, 0.4, "Per 1 standard deviation", size=16, bold=True, color=TEAL)
for k, (term, label) in enumerate([("uninsured_dep_share", "Uninsured"),
                                   ("unreal_loss_to_adj_equity", "Loss ratio"), ("log_total_assets", "Size")]):
    y = 2.75 + k * 1.25
    m = mag.loc[term]
    text(s, 9.5, y, 3.0, 1.2, [
        (num(m["car_change_per_1sd"] * 100) + " pts", {"size": 26, "font": HEAD, "color": TEAL if k == 0 else INK}),
        (f"{label}; 95% CI {num(m['ci95_low_per_1sd'] * 100, 1)} to {num(m['ci95_high_per_1sd'] * 100, 1)}",
         {"size": 13, "color": MUTED}),
    ])

# ---------------------------------------------------------------- 6. keeping it honest
s = new_slide(6, "How we kept it honest", "Three checks that changed what we report",
              "audits/03 and 05 (instructor audits), audits/amendments_check.md, "
              "outputs/regression_not_resubmitted.csv, specs_tried.md, DECISIONS.md", (
                  "1: SVB was in our first regression. The instructor audit pointed out it is the event itself, "
                  "with a one-day CAR; in our 12-bank version it flipped the sign of the loss-ratio slope. Now "
                  "failed banks are out and reported separately. 2: our own check found that many banks resubmitted their "
                  "12/31/2022 call report after the event, after an FDIC letter about uninsured deposits. "
                  "We pulled the numbers as first published in the Feb 2023 10-Ks: two banks moved a lot. "
                  "3: every specification we ran is logged, and the full-sample filters were committed before "
                  "any full-sample data existed."))
checks = [
    ("Failed banks out", "SVB and Signature are the shock, not a reaction to it, and their CARs cover "
     "fewer days. They are out of the main spec; putting them back makes the uninsured slope steeper "
     f"({num(with_failed.loc['uninsured_dep_share', 'coef'])} vs. {num(main.loc['uninsured_dep_share', 'coef'])})."),
    ("Look-ahead in the data", f"{n_resub} of {len(sample)} holding companies resubmitted their 12/31/2022 call report "
     f"after the event. Using only banks that never did: same sign "
     f"({num(notres.loc['uninsured_dep_share', 'coef'])}, p = {notres.loc['uninsured_dep_share', 'p_value']:.2f})."),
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
both = today[(today["uninsured_dep_share"] >= SCREEN_CUTOFF) & (today["unreal_loss_to_adj_equity"] >= SCREEN_CUTOFF)]
both = both.sort_values("unreal_loss_to_adj_equity", ascending=False)
assert len(both) >= 1, "no bank above the screen cutoff: rethink this slide"
cut = pct(SCREEN_CUTOFF)
s = new_slide(7, f"Live demo: {DASHBOARD}", f"Who looks like SVB today? ({report_date} call reports)",
              "outputs/today_screen.csv; SVB from outputs/analysis_sample.csv", (
                  f"Switch to the dashboard: Interactive fragility screen tab, which opens on the latest call "
                  f"reports. Set both sliders to {SCREEN_CUTOFF:.2f} and sort by losses / adjusted equity: these "
                  "are the banks. None is close to SVB on both measures. Caveat: the screen covers the banks in "
                  "our sample that still file; banks that failed or merged since 2023 (SVB, Signature, First "
                  "Republic, Comerica) do not appear."))
rows = [["Holding company", "Uninsured share", "Loss ratio"]]
for r in both.head(6).itertuples():
    rows.append([r.ticker, pct(r.uninsured_dep_share), pct(r.unreal_loss_to_adj_equity)])
rows.append(["SVB, 12/31/2022", pct(svb["uninsured_dep_share"]), pct(svb["unreal_loss_to_adj_equity"])])
table(s, 0.6, 2.0, 7.2, rows, [3.0, 2.1, 2.1], size=16, highlight_row=len(rows) - 1)
lead = both.iloc[0]
box(s, 8.3, 2.0, 4.45, 3.7, TINT)
text(s, 8.6, 2.25, 3.9, 3.4, [
    (f"{len(both)} of {len(today)} banks are at {cut} or more on both", {"size": 20, "font": HEAD, "bold": True,
                                                                     "color": TEAL}),
    (f"The closest to SVB is {lead['ticker']}: {pct(lead['uninsured_dep_share'])} uninsured, losses of "
     f"{pct(lead['unreal_loss_to_adj_equity'])} of adjusted equity.", {"size": 16}),
    (f"SVB had {pct(svb['uninsured_dep_share'])} and {pct(svb['unreal_loss_to_adj_equity'])}.", {"size": 16}),
    (f"Screen covers the {len(today)} sample holding companies that still file; "
     f"{len(sample) - len(today)} have failed, merged or delisted since 2023.", {"size": 13, "color": MUTED}),
])

# ---------------------------------------------------------------- 8. takeaway and next step
c = counts.set_index(counts["step"].str[:1])
s = new_slide(8, "Takeaway", "The ratios show who can run. They don't yet show who will.",
              "outputs/v1_universe_counts.csv; DECISIONS.md (\"v1 full sample\")", (
                  "Close on the main point. Across the full sample, uninsured deposits did predict who the "
                  "market punished, by a modest amount; unrealized securities losses did not. Our hypothesis "
                  "expected neither to matter, so the data partly reject it. The measures explain little of the "
                  "variation overall. On the right: how the sample was built, with every step counted and the "
                  "rules fixed before the data existed. Then open for questions, with the dashboard ready."))
u_sd = mag.loc["uninsured_dep_share", "car_change_per_1sd"]
text(s, 0.6, 2.0, 6.4, 3.4, [
    (f"Across {n_main} listed banks, more uninsured deposits meant a bigger drop: "
     f"{abs(u_sd) * 100:.1f} points of CAR per standard deviation.", {"size": 20, "font": HEAD}),
    ("Unrealized securities losses did not predict the drop. Our hypothesis expected neither to matter; "
     "for uninsured deposits, the data say otherwise.", {"size": 16}),
    (f"The measures explain little overall (R² = {main['r_squared'].iloc[0]:.2f}): exposure on paper is "
     "not the same as a run.", {"size": 16, "color": MUTED}),
], size=18)
steps = [("Listed bank holding companies (NY Fed link)", int(c.loc["1", "entities"])),
         ("File a 12/31/2022 call report", int(c.loc["2", "entities"])),
         ("Total assets of $1 billion or more", int(c.loc["3", "entities"])),
         ("Traded Mar 8, 2023 and 200+ days in 2022", int(c.loc["5", "entities"])),
         ("In the regression (failed banks out, all measures)", int(c.loc["7", "entities"]))]
last = len(steps) - 1
for k, (label, n) in enumerate(steps):
    y = 1.95 + k * 0.9
    box(s, 7.5 + k * 0.2, y, 5.25 - k * 0.2, 0.75, TEAL if k == last else TINT)
    text(s, 7.7 + k * 0.2, y + 0.08, 1.1, 0.6, str(n), size=24, font=HEAD,
         color=WHITE if k == last else TEAL, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 8.85 + k * 0.2, y + 0.08, 3.8 - k * 0.2, 0.6, label, size=13,
         color=WHITE if k == last else INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.5, 6.5, 5.25, 0.4, "Every step counted in outputs/v1_universe_counts.csv.", size=12, color=MUTED)
text(s, 0.6, 5.4, 6.6, 0.9, ["Questions?", ("Live demo: " + DASHBOARD, {"size": 16, "bold": False, "color": TEAL})],
     size=22, bold=True, font=HEAD, color=INK)

prs.save(DECK)
print(f"Wrote {DECK.relative_to(ROOT)} ({len(prs.slides)} slides)")
