"""
07_build_presentation.py

Builds the class presentation, Team-Helble-Final-Presentation.pptx, from the
files in outputs/. Every number on a slide is read from outputs/, so rerunning
this script after the pipeline refreshes every slide.

Six slides for a 9-minute talk, following the instructor's guidance for the
Dec 1/3 presentations: a title slide, a problem statement summarizing the project,
then a hook, the approach (brief), what we found, what it means. No bios. The dashboard holds the full detail (robustness tables, the full screen);
the slides only point to it. Speaker notes on each slide give the timing.

Inputs : outputs/analysis_sample.csv, regression_main.csv, regression_with_failed.csv,
         regression_main_magnitudes.csv, regression_not_resubmitted.csv, today_screen.csv,
         v1_universe_counts.csv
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
SCREEN_CUTOFF = 0.40  # slide 6: banks with both measures at or above this today (same as both dashboard sliders at 0.40)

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

svb = sample.set_index("ticker").loc["SIVB"]
others = sample[sample["in_main_spec"]]  # the banks in the main regression
n_main = int(main["n_obs"].iloc[0])
report_date = str(today["report_period"].iloc[0]).zfill(8)           # latest call reports, e.g. 09302026
report_date = f"{report_date[:2]}/{report_date[2:4]}/{report_date[4:]}"

# The slide titles state these results. Stop if a rerun ever changes them, so a
# title can never contradict the numbers under it.
assert main.loc["uninsured_dep_share", "coef"] < 0 and main.loc["uninsured_dep_share", "p_value"] < 0.05
assert main.loc["unreal_loss_to_adj_equity", "p_value"] > 0.10
assert main.loc["log_total_assets", "coef"] < 0 and main.loc["log_total_assets", "p_value"] < 0.05


def pct(x, digits=0):
    """0.939 -> '94%'. True minus sign for negatives."""
    return f"{x * 100:.{digits}f}%".replace("-", "\u2212")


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
text(s, 6.3, 2.0, 6.4, 2.6, [
    ("The question", {"size": 14, "bold": True, "color": TEAL}),
    ("When SVB failed in March 2023, did listed banks with more uninsured deposits "
     "and larger unrealized securities losses fall more?", {"size": 22, "font": HEAD}),
    ("And using the same measures, which banks look most fragile today?", {"size": 22, "font": HEAD}),
])
text(s, 6.3, 5.2, 6.4, 1.4, [
    ("Marc Chammas  ·  Mithran Moses", {"size": 16, "space_after": 2}),
    ("Lucas Koranda  ·  Riley Stone", {"size": 16, "space_after": 4}),
    (f"Event study of {n_main} U.S. listed bank holding companies", {"size": 14, "color": MUTED}),
])
s.notes_slide.notes_text_frame.text = (
    "About 15 seconds. No bios: say the title and the question, then move on.")

# ---------------------------------------------------------------- 2. problem statement: the project on one slide
s = new_slide(2, "Problem statement", "What we set out to solve, and how",
              "PROPOSAL.md; DECISIONS.md; outputs/regression_main.csv, today_screen.csv", (
                  "About 1 minute: the whole project in four boxes. The problem: in March 2023, depositors ran on "
                  "SVB in hours, and regulators had to backstop all depositors. The question: did the market "
                  "punish other banks that looked like SVB on paper, and who looks like that now? How: we take "
                  "each bank's balance sheet from the last call report before the run, measure each stock's "
                  "drop beyond what the market predicts, and compare across all listed banks. What we built: "
                  "the estimates, a screen on the latest call reports, and the live dashboard. Our hypothesis "
                  "was that neither measure would matter much."))
panels = [
    ("The problem", "SVB's depositors ran within hours in March 2023, and regulators had to back all "
     "deposits. Supervisors and investors need to spot SVB-like banks before a run, from public data."),
    ("Our question", "Did listed banks with more uninsured deposits and larger unrealized bond losses see "
     "their stock fall more? Which banks look like that today? Our hypothesis: neither would matter much."),
    ("How we did it", f"12/31/2022 call reports linked to CRSP stock returns. We regress each bank's "
     f"abnormal return over Mar 9-13, 2023 on the two measures and size, across {n_main} banks."),
    ("What we built", f"Estimates of how much each measure mattered, a screen of {len(today)} banks on "
     f"the {report_date} call reports, and a live dashboard with every result."),
]
for i, (head_text, body) in enumerate(panels):
    x, y = 0.6 + (i % 2) * 6.15, 1.9 + (i // 2) * 2.5
    box(s, x, y, 5.95, 2.35, TINT)
    badge(s, x + 0.3, y + 0.3, str(i + 1))
    text(s, x + 1.05, y + 0.33, 4.6, 0.5, head_text, size=20, bold=True, font=HEAD, color=INK)
    text(s, x + 1.05, y + 0.9, 4.6, 1.3, body, size=15, color=INK)

# ---------------------------------------------------------------- 3. hook: SVB, and the question
s = new_slide(3, "Why SVB", "SVB had both vulnerabilities at once",
              "outputs/analysis_sample.csv (12/31/2022 call reports; CRSP returns)", (
                  "About 1 minute. Open with SVB: on its last call report before it failed, 94% "
                  "of its deposits were uninsured, and its unrealized bond losses nearly equaled its equity. "
                  "Point at the medians: the typical listed bank was far from SVB on both. Then ask the "
                  "question at the bottom: did banks that looked more like SVB fall more in those three days, "
                  "and which banks look like it today?"))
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
text(s, 0.6, 6.15, 12.1, 0.6, "Did banks that looked like SVB fall more? And which ones look like it today?",
     size=22, font=HEAD, italic=True, color=TEAL)

# ---------------------------------------------------------------- 4. approach (brief) and the sample
c = counts.set_index(counts["step"].str[:1])
s = new_slide(4, "Our approach", f"{n_main} listed banks, one three-day window",
              "code/02, 04b, 06; outputs/v1_universe_counts.csv; DECISIONS.md (\"v1 full sample\")", (
                  "About 1 minute; keep it short. Left: four steps. Call reports are filed by banks, but the "
                  "stock belongs to the holding company, so we add up each company's banks first. We match to "
                  "CRSP by ID, never by ticker, so failed banks stay in. The market model is fit on 2022; the "
                  "window is Mar 9, 10 and 13, before Credit Suisse. SVB and Signature failed inside the window: "
                  "they are the shock, so they are out of the regression. Right: every listed bank holding "
                  "company, and how many pass each filter. The filters were written down before we had the data."))
steps = [
    ("Balance sheets", "12/31/2022 call reports, each holding company's banks added up."),
    ("Link to stock", "NY Fed link file to CRSP. Never by ticker, so failed banks stay in."),
    ("Stock reaction", "Market model vs. SPY on 2022. CAR over Mar 9, 10, 13, 2023."),
    ("Regression", "CAR on uninsured share, loss ratio and size. SVB and Signature out."),
]
for k, (head_text, body) in enumerate(steps):
    y = 1.95 + k * 1.08
    badge(s, 0.6, y, str(k + 1))
    text(s, 1.4, y - 0.02, 5.6, 0.4, head_text, size=19, bold=True, font=HEAD, color=INK)
    text(s, 1.4, y + 0.42, 5.6, 0.6, body, size=15, color=INK)
funnel = [("Listed bank holding companies (NY Fed link)", int(c.loc["1", "entities"])),
          ("File a 12/31/2022 call report", int(c.loc["2", "entities"])),
          ("Total assets of $1 billion or more", int(c.loc["3", "entities"])),
          ("Traded Mar 8, 2023 and 200+ days in 2022", int(c.loc["5", "entities"])),
          ("In the regression (failed banks out, all measures)", int(c.loc["7", "entities"]))]
assert funnel[-1][1] == n_main
last = len(funnel) - 1
for k, (label, n) in enumerate(funnel):
    y = 1.95 + k * 0.9
    box(s, 7.5 + k * 0.2, y, 5.25 - k * 0.2, 0.75, TEAL if k == last else TINT)
    text(s, 7.7 + k * 0.2, y + 0.08, 1.1, 0.6, str(n), size=24, font=HEAD,
         color=WHITE if k == last else TEAL, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 8.85 + k * 0.2, y + 0.08, 3.8 - k * 0.2, 0.6, label, size=13,
         color=WHITE if k == last else INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.5, 12.1, 0.4, "Loss ratio = (HTM loss + AFS loss) / (total equity + AFS loss).  "
     "Every filter step is counted in outputs/v1_universe_counts.csv.", size=12, color=MUTED)

# ---------------------------------------------------------------- 5. what we found
s = new_slide(5, "What we found", "Uninsured deposits predicted the drop; bond losses did not",
              "outputs/analysis_sample.csv, regression_main.csv, regression_main_magnitudes.csv, "
              "regression_with_failed.csv, regression_not_resubmitted.csv", (
                  "About 3 minutes: this is the main slide. The chart: each dot is a bank. Bond losses on the "
                  "x-axis do not line up with the stock drop. JPM and WAL had similar ratios; WAL fell far more. "
                  "The panel: across the 300 banks, one standard deviation more uninsured deposits meant about "
                  "1.3 points more of a drop, and that is statistically significant. Bond losses: zero. Bigger "
                  "banks fell a bit more. The measures explain little overall (low R-squared). The result holds "
                  "with SVB and Signature put back in, and using only call reports never revised after the "
                  "event. Full tables are on the dashboard."))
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
# Right panel: the regression in CAR points per one standard deviation, with p-values.
box(s, 9.0, 1.9, 3.75, 4.8, TINT)
text(s, 9.3, 2.05, 3.2, 0.7, [("Per 1 standard deviation", {"size": 16, "bold": True, "color": TEAL}),
                              (f"Main regression, {n_main} banks", {"size": 12, "color": MUTED})])
for k, (term, label) in enumerate([("uninsured_dep_share", "Uninsured share"),
                                   ("unreal_loss_to_adj_equity", "Loss ratio"), ("log_total_assets", "Size")]):
    y = 2.85 + k * 0.95
    pts = mag.loc[term, "car_change_per_1sd"] * 100
    text(s, 9.3, y, 3.2, 0.9, [
        (("0.0" if abs(pts) < 0.05 else num(pts, 1)) + " pts of CAR",
         {"size": 24, "font": HEAD, "color": TEAL if k == 0 else INK, "space_after": 0}),
        (f"{label}  (p = {main.loc[term, 'p_value']:.2f})", {"size": 13, "color": MUTED}),
    ])
text(s, 9.3, 5.65, 3.2, 1.0,
     f"R² = {main['r_squared'].iloc[0]:.2f}. Uninsured slope: {num(main.loc['uninsured_dep_share', 'coef'])} "
     f"main; {num(with_failed.loc['uninsured_dep_share', 'coef'])} with SVB and Signature put back in; "
     f"{num(notres.loc['uninsured_dep_share', 'coef'])} on call reports never revised after the event.",
     size=11, color=INK)
assert with_failed.loc["uninsured_dep_share", "coef"] < 0 and notres.loc["uninsured_dep_share", "coef"] < 0

# ---------------------------------------------------------------- 6. what it means, and who looks like SVB today
both = today[(today["uninsured_dep_share"] >= SCREEN_CUTOFF) & (today["unreal_loss_to_adj_equity"] >= SCREEN_CUTOFF)]
both = both.sort_values("unreal_loss_to_adj_equity", ascending=False)
assert len(both) >= 1, "no bank above the screen cutoff: rethink this slide"
# The slide says no bank today is near SVB: every bank is at least 20 points below SVB on one of the measures.
assert ((both["uninsured_dep_share"] <= svb["uninsured_dep_share"] - 0.20)
        | (both["unreal_loss_to_adj_equity"] <= svb["unreal_loss_to_adj_equity"] - 0.20)).all()
cut = pct(SCREEN_CUTOFF)
s = new_slide(6, "What it means", "The ratios show who can run. They don't yet show who will.",
              f"outputs/regression_main_magnitudes.csv, today_screen.csv ({report_date} call reports); "
              "SVB from outputs/analysis_sample.csv", (
                  "About 2 minutes, then questions. Left: the takeaway. Uninsured deposits did predict who "
                  "the market punished, by a modest amount; bond losses did not. Our hypothesis expected "
                  "neither to matter, so the data partly reject it. Exposure on paper is not the same as a run. "
                  f"Right: the same two measures on the latest call reports ({report_date}). These banks are at "
                  f"{cut} or more on both; none is near SVB. Caveat: banks that failed or merged since 2023 are "
                  "not in the screen. Close by pointing to the dashboard for the full screen and every robustness "
                  "check; don't demo it live."))
u_sd = mag.loc["uninsured_dep_share", "car_change_per_1sd"]
text(s, 0.6, 2.0, 6.3, 3.9, [
    (f"Across {n_main} listed banks, more uninsured deposits meant a bigger drop: "
     f"{abs(u_sd) * 100:.1f} points of CAR per standard deviation.", {"size": 20, "font": HEAD}),
    ("Unrealized bond losses did not predict the drop. Our hypothesis expected neither to matter; "
     "for uninsured deposits, the data say otherwise.", {"size": 16}),
    (f"The measures explain little overall (R² = {main['r_squared'].iloc[0]:.2f}): exposure on paper is "
     "not the same as a run.", {"size": 16, "color": MUTED}),
], size=18)
rows = [["Today: closest to SVB", "Uninsured", "Loss ratio"]]
for r in both.head(5).itertuples():
    rows.append([r.ticker, pct(r.uninsured_dep_share), pct(r.unreal_loss_to_adj_equity)])
rows.append(["SVB, 12/31/2022", pct(svb["uninsured_dep_share"]), pct(svb["unreal_loss_to_adj_equity"])])
table(s, 7.4, 2.0, 5.35, rows, [2.55, 1.4, 1.4], size=14, highlight_row=len(rows) - 1)
text(s, 7.4, 5.3, 5.35, 0.8,
     f"{len(both)} of {len(today)} banks still filing are at {cut} or more on both ({report_date}). "
     f"None is near SVB.", size=13, color=MUTED)
text(s, 0.6, 6.15, 12.1, 0.5, f"Full results, robustness checks and the screen for every bank: {DASHBOARD}",
     size=16, bold=True, color=TEAL)

prs.save(DECK)
print(f"Wrote {DECK.relative_to(ROOT)} ({len(prs.slides)} slides)")
