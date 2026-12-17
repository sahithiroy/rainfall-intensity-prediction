"""Build the Rainfall Intensity Prediction First Review deck (proposal stage: no model results shown) on the SVCE (Batch 14) template.

Keeps the template's slide master (red frame, SVCE logo, title rule) and its title slide,
removes the old content slides, and adds new ones.
Usage: python build_first_review.py <template.pptx> <out.pptx>
"""
import copy
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

TEMPLATE, OUT = sys.argv[1], sys.argv[2]

# Template colours
NAVY, DNAVY, RED, GREEN, TEAL, GOLD, PURPLE, BLUE = (
    "1F4E79", "0B2C54", "C0392B", "1E8449", "17A589", "D68910", "7D3C98", "2E86C1")
TINT = {NAVY: "EBF5FB", BLUE: "EBF5FB", RED: "FDEDEC", GREEN: "EAFAF1", TEAL: "E8F8F5",
        GOLD: "FFF8E7", PURPLE: "F4ECF7"}
INK, GREY, WHITE = "222222", "595959", "FFFFFF"
MAGENTA, CYAN = "FF00FF", "00B0F0"
TITLE_FONT, BODY_FONT, SYM_FONT = "Trebuchet MS", "Times New Roman", "Segoe UI Symbol"

prs = Presentation(TEMPLATE)
LAYOUT = prs.slide_layouts[0]

# ---- drop every slide except the title slide ------------------------------------------
sld_ids = prs.slides._sldIdLst
for sld in list(sld_ids)[1:]:
    prs.part.drop_rel(sld.rId)
    sld_ids.remove(sld)


# ---- helpers ------------------------------------------------------------------------------
def rgb(h):
    return RGBColor.from_string(h)


def _strip_style(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def fill_text(tf, paras, anchor=MSO_ANCHOR.TOP, margin=0.06):
    """paras: list of dicts {runs:[(text, {size,bold,color,font,italic})], align, after, before, line}"""
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("left", "right", "top", "bottom"):
        setattr(tf, f"margin_{side}", Inches(margin))
    tf.auto_size = None
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get("align", PP_ALIGN.LEFT)
        para.space_after = Pt(p.get("after", 0))
        para.space_before = Pt(p.get("before", 0))
        if "line" in p:
            para.line_spacing = p["line"]
        for text, o in p["runs"]:
            r = para.add_run()
            r.text = text
            f = r.font
            f.size = Pt(o.get("size", 16))
            f.bold = o.get("bold", False)
            f.italic = o.get("italic", False)
            f.name = o.get("font", BODY_FONT)
            f.color.rgb = rgb(o.get("color", INK))


def P(*runs, **kw):
    """Paragraph shorthand: P(("text", {opts}), ..., align=..., after=...)"""
    return dict(runs=list(runs), **kw)


def R(text, size=16, bold=False, color=INK, font=BODY_FONT, italic=False):
    return (text, dict(size=size, bold=bold, color=color, font=font, italic=italic))


def text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, margin=0.06, name=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_text(tb.text_frame, paras, anchor, margin)
    if name:
        tb.name = name
    return tb


def shape(slide, kind, x, y, w, h, fill=None, line=None, line_w=1.0, paras=None,
          anchor=MSO_ANCHOR.MIDDLE, margin=0.08, name=None, radius=0.08):
    sp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    _strip_style(sp)
    if fill:
        sp.fill.solid()
        sp.fill.fore_color.rgb = rgb(fill)
    else:
        sp.fill.background()
    if line:
        sp.line.color.rgb = rgb(line)
        sp.line.width = Pt(line_w)
    else:
        sp.line.fill.background()
    if kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        sp.adjustments[0] = radius
    if paras:
        fill_text(sp.text_frame, paras, anchor, margin)
    if name:
        sp.name = name
    return sp


def circle(slide, x, y, d, label, color, size=16, font=BODY_FONT, fc=WHITE):
    return shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill=color,
                 paras=[P(R(label, size, True, fc, font), align=PP_ALIGN.CENTER)], margin=0)


def line(slide, x1, y1, x2, y2, color=GREY, w=1.5, arrow=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(w)
    if arrow:
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
    return c


def new_slide(title, page, notes=""):
    s = prs.slides.add_slide(LAYOUT)
    text(s, 0.32, 0.21, 7.62, 0.5, [P(R(title, 22, True, "000000", TITLE_FONT))],
         anchor=MSO_ANCHOR.MIDDLE, name="Title")
    text(s, 8.38, 7.1, 1.15, 0.25, [P(R(f"Pg. {page}", 9, False, "7F7F7F", "Calibri"), align=PP_ALIGN.RIGHT)],
         anchor=MSO_ANCHOR.MIDDLE, margin=0.02, name="Page number")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def card(slide, x, y, w, h, color, heading, body, badge=None, badge_font=BODY_FONT, hsize=15, bsize=14,
         foot=None, foot_h=0.8):
    """Tinted rounded card with an optional coloured badge circle, a heading, body text and a
    white footer panel (foot = (label, text)) along the bottom."""
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=TINT[color], radius=0.06)
    if foot:
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.12, y + h - foot_h - 0.12, w - 0.24, foot_h, fill=WHITE,
              radius=0.12, paras=[P(R(foot[0] + " ", 13, True, color), R(foot[1], 13))],
              anchor=MSO_ANCHOR.MIDDLE, margin=0.08)
        h -= foot_h + 0.1
    tx = x + 0.15
    if badge is not None:
        circle(slide, x + 0.15, y + 0.15, 0.5, badge, color, 16 if badge_font == BODY_FONT else 15, badge_font)
        text(slide, x + 0.75, y + 0.12, w - 0.9, 0.56, [P(R(heading, hsize, True, color))],
             anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
        text(slide, tx, y + 0.78, w - 0.3, h - 0.88, [P(R(body, bsize))], margin=0.02)
    else:
        text(slide, tx, y + 0.12, w - 0.3, 0.4, [P(R(heading, hsize, True, color))], margin=0.02)
        text(slide, tx, y + 0.55, w - 0.3, h - 0.65, [P(R(body, bsize))], margin=0.02)


def table(slide, x, y, w, col_w, rows, head_color=NAVY, size=12, row_h=0.36, highlight=None):
    """Native table: rows[0] is the header. highlight = {row_index: tint colour}."""
    gf = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = gf.table
    tbl.first_row = True
    tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(head_color)
            else:
                c.fill.fore_color.rgb = rgb((highlight or {}).get(i, WHITE if i % 2 else "F4F6F9"))
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.text_frame.word_wrap = True
            r = c.text_frame.paragraphs[0].add_run()
            r.text = val
            f = r.font
            f.size = Pt(size)
            f.name = BODY_FONT
            f.bold = i == 0 or j == 0
            f.color.rgb = rgb(WHITE if i == 0 else (head_color if j == 0 else INK))
    return gf


# ---- 1 Title slide: reuse the template's slide, swap the text ------------------------------
t = prs.slides[0]
TITLE_TEXT = {
    "AGRIARBITRAGE": "RAINFALL INTENSITY PREDICTION",
    "Automated Agricultural Supply Chain & Mandi Price Arbitrage Agent":
        "Machine Learning-Based Prediction using Meteorological Parameters",
    "TADAKARA DINESH": "S. MEGHANA", "POTLI LAKSHMI REDDY": "J. JANAKI",
    "SETTIPALLE SANJEEVA MANASA": "V. YAGNA SRI", "VELLORE SIVA SAI TEJOMAYEE": "T. JYOTHSNA PRIYA",
    "(23BFA05426)": "(23BFA05418)", "(23BFA05410)": "(24BFA05L36)",
    "(23BFA05413)": "(23BFA05448)", "(23BFA05451)": "(23BFA05438)",
    "Batch No: 14   |   Academic Year: 2026–27": "Batch No: 11   |   Academic Year: 2026–27",
    "S. Mohammad Rafi": "______________________",
    "Asst. Professor, Dept. of CSE": "Designation, Dept. of CSE",
}
for sh in t.shapes:
    if sh.has_text_frame:
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                if r.text in TITLE_TEXT:
                    r.text = TITLE_TEXT[r.text]
t.notes_slide.notes_text_frame.text = (
    "Introduce the team, the guide and the title. One line: we predict HOW HEAVILY it rains in an hour, "
    "not just whether it rains.")

page = 2

# ---- 2 Outline -----------------------------------------------------------------------------
s = new_slide("OUTLINE", page, "Walk through the agenda for this first review.")
items = ["Abstract", "Introduction", "Existing Work", "Existing Work Drawbacks", "Proposed Work",
         "Proposed Work Perspectives", "Methodology & Meteorological Parameters",
         "Rainfall Occurrence & Intensity Prediction", "Machine Learning Algorithms", "System Architecture",
         "Hardware & Software Requirements", "Algorithms & Decision Logic", "Algorithm Flowchart", "Future Work Proposals"]
for i, tx in enumerate(items):
    col, row = divmod(i, 7)
    x, y = 0.55 + col * 4.55, 1.12 + row * 0.82
    circle(s, x, y, 0.55, str(i + 1), NAVY if col == 0 else TEAL, 16)
    text(s, x + 0.7, y - 0.04, 3.75, 0.63, [P(R(tx, 15, True, INK))], anchor=MSO_ANCHOR.MIDDLE)

# ---- 3 Abstract ----------------------------------------------------------------------------
page += 1
s = new_slide("PROJECT ABSTRACT", page,
              "Summarise: the problem (most studies only say rain / no rain), what we predict (hourly "
              "intensity in 4 classes), the data we use and the models we will compare. No results yet: this is the proposal stage.")
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 1.05, 5.65, 5.85, fill="F7F9FC", radius=0.03)
text(s, 0.6, 1.2, 5.25, 5.6, [
    P(R("Rainfall information is vital for agriculture, irrigation, flood warning and water management, "
        "yet most machine-learning studies only predict whether it will rain.", 15), after=8, line=1.08),
    P(R("This project predicts rainfall ", 15), R("intensity", 15, True, NAVY),
      R(", the rain rate in mm per hour, in four classes: No Rain, Light, Moderate and Heavy.", 15),
      after=8, line=1.08),
    P(R("Eight years (2018–2025) of hourly ERA5 weather data for Tirupati will be cleaned and enriched with "
        "tendency and rain-history features. An XGBoost classifier will be compared with Decision Tree, SVM "
        "and Random Forest. SHAP will explain the predictions, and a Streamlit web app will make them usable "
        "by farmers and planners.", 15), line=1.08),
])
for i, (val, lab, color) in enumerate([("8 years", "of hourly weather data", GREEN),
                                       ("38", "input features planned", NAVY),
                                       ("4", "rainfall-intensity classes", TEAL)]):
    y = 1.05 + i * 2.0
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.3, y, 3.15, 1.8, fill=TINT[color], radius=0.06)
    text(s, 6.45, y + 0.2, 2.85, 0.85, [P(R(val, 34, True, color, TITLE_FONT))], anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
    text(s, 6.45, y + 1.08, 2.85, 0.55, [P(R(lab, 15))], margin=0.02)

# ---- 4 Introduction ------------------------------------------------------------------------
page += 1
s = new_slide("INTRODUCTION", page,
              "Why intensity matters: light rain helps crops, heavy rain floods them. Then show the four "
              "classes on the right; the limits are the AMS rain-rate categories.")
rows = [
    ("1", GREEN, "Rainfall drives agriculture",
     "About half of India's net sown area is rain-fed, so planning depends on rain."),
    ("2", NAVY, "Two monsoons and cyclones",
     "Tirupati gets rain from the south-west and north-east monsoons, plus cyclones."),
    ("3", RED, "How much matters, not just if",
     "Light rain helps crops; heavy rain causes waterlogging and flash floods."),
    ("4", PURPLE, "Many interacting parameters",
     "Humidity, pressure, cloud, wind and temperature interact non-linearly; ML can learn this."),
]
for i, (n, color, head, body) in enumerate(rows):
    y = 1.1 + i * 1.45
    circle(s, 0.45, y + 0.05, 0.55, n, color, 16)
    text(s, 1.15, y, 4.75, 0.42, [P(R(head, 16, True, color))], margin=0.02)
    text(s, 1.15, y + 0.42, 4.75, 0.95, [P(R(body, 14))], margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.15, 1.1, 3.3, 5.75, fill=DNAVY, radius=0.05)
text(s, 6.35, 1.25, 2.9, 0.45, [P(R("Four intensity classes", 16, True, WHITE))], margin=0.02)
for j, (name, rate, color) in enumerate([("No Rain", "< 0.1 mm/h", "7F8C8D"), ("Light", "0.1 – 2.5 mm/h", BLUE),
                                         ("Moderate", "2.5 – 7.6 mm/h", GOLD), ("Heavy", "> 7.6 mm/h", RED)]):
    y = 1.85 + j * 1.05
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.35, y, 2.9, 0.88, fill="16406E", radius=0.1)
    circle(s, 6.47, y + 0.19, 0.5, str(j), color, 15)
    text(s, 7.1, y + 0.06, 2.1, 0.38, [P(R(name, 15, True, WHITE))], margin=0.02)
    text(s, 7.1, y + 0.44, 2.1, 0.38, [P(R(rate, 13, False, "BFDBF7"))], margin=0.02)
text(s, 6.35, 6.1, 2.9, 0.6, [P(R("Limits: AMS rain-rate categories", 12, False, "BFDBF7", italic=True))], margin=0.02)

# ---- 5 Existing work -----------------------------------------------------------------------
page += 1
s = new_slide("EXISTING WORK", page,
              "The first card is our base paper. The others show what earlier studies achieved. All of them "
              "predict rain or no rain, or a rainfall amount; none predicts intensity classes.")
ew = [
    (NAVY, "Pathan et al., 2025", "Base paper, IEEE Access. CART, SVM, KNN, DNN, LSTM, 1D-CNN on NOAA daily data.",
     ("Result:", "67–83%, binary only")),
    (TEAL, "Manandhar et al., 2019", "IEEE TGRS. ML classifier on a Singapore station.",
     ("Result:", "79.6%; PWV, radiation key")),
    (PURPLE, "Macabiog et al., 2019", "HNICEM. LDA, CART, SVM, ANN, KNN, Philippines.",
     ("Result:", "KNN best at 81%")),
    (GOLD, "Gad & Hosahalli, 2022", "IJCA. LR, SVM, CART, KNN, RF, XGBoost, ANN.",
     ("Result:", "tree ensembles among best")),
    (GREEN, "Bagirov & Mahmood, 2018", "Water Resour. Manage. SVR, MLR, KNN, ANN, 24 stations.",
     ("Result:", "SVM, ANN best")),
]
for i, (color, head, body, foot) in enumerate(ew):
    col, row = i % 3, i // 3
    card(s, 0.4 + col * 3.07, 1.1 + row * 2.95, 2.9, 2.75, color, head, body, foot=foot, foot_h=0.62)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4 + 2 * 3.07, 1.1 + 2.95, 2.9, 2.75, fill=DNAVY, radius=0.06)
text(s, 6.69, 4.2, 2.6, 2.5, [
    P(R("The gap", 16, True, "F7C873"), after=6),
    P(R("None of these predicts rainfall intensity classes with an explainable model and a usable "
        "interface.", 14, False, WHITE))], margin=0.02)

# ---- 6 Existing work drawbacks -------------------------------------------------------------
page += 1
s = new_slide("EXISTING WORK DRAWBACKS", page,
              "Drawbacks of the base paper's system. The big one: a yes/no answer can't tell light drizzle "
              "from a flood-causing downpour.")
dr = [
    ("Binary output only", "Says if it rains, not how heavily."),
    ("Few, weak features", "No humidity, pressure or cloud cover; at most 11 features."),
    ("Modest performance", "Accuracy 67–83%; precision and recall about 0.5–0.6."),
    ("Small daily data", "5 years of daily data; Canada lost 35% of rows to nulls."),
    ("No explainability or tool", "No per-prediction explanation and no app for end users."),
]
for i, (head, body) in enumerate(dr):
    y = 1.1 + i * 1.16
    circle(s, 0.45, y + 0.08, 0.5, "✕", RED, 16, SYM_FONT)
    text(s, 1.1, y, 4.85, 0.4, [P(R(head, 16, True, RED))], margin=0.02)
    text(s, 1.1, y + 0.4, 4.85, 0.68, [P(R(body, 14))], margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.2, 1.1, 3.25, 5.75, fill=TINT[RED], radius=0.05)
text(s, 6.4, 1.3, 2.85, 0.4, [P(R("Same answer, different risk", 15, True, RED))], margin=0.02)
for j, (rate, what, color) in enumerate([("0.3 mm/h", "drizzle", BLUE), ("12 mm/h", "downpour", RED)]):
    y = 1.85 + j * 1.35
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.4, y, 2.85, 1.15, fill=WHITE, radius=0.1)
    text(s, 6.55, y + 0.08, 2.6, 0.5, [P(R(rate, 22, True, color, TITLE_FONT), R("  " + what, 14))],
         anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
    text(s, 6.55, y + 0.62, 2.6, 0.45, [P(R("Binary model says: ", 13), R("Rain", 13, True, INK))], margin=0.02)
text(s, 6.4, 4.65, 2.85, 2.0, [
    P(R("A yes/no model gives both the same label. A farmer or a flood cell needs to know which one "
        "is coming.", 14))], margin=0.02)

# ---- 7 Proposed work -----------------------------------------------------------------------
page += 1
s = new_slide("PROPOSED WORK", page,
              "Left to right: the hourly weather inputs, the pipeline, and what the user gets back. "
              "The current hour's rain is never an input.")
text(s, 0.4, 0.95, 9.05, 0.5, [P(R("Given the weather in an hour and the hours before it, predict how heavily it is "
                                     "raining in that hour.", 14, False, GREY, italic=True))],
     anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 1.6, 2.55, 5.25, fill=TINT[NAVY], radius=0.05)
text(s, 0.55, 1.7, 2.3, 0.4, [P(R("Hourly inputs", 16, True, NAVY))], margin=0.02)
text(s, 0.55, 2.15, 2.3, 3.2, [P(R("✓  ", 14, True, GREEN, SYM_FONT), R(tx, 14), after=6) for tx in [
    "Temperature, dew point", "Relative humidity", "Sea-level pressure", "Cloud cover (4 layers)",
    "Wind speed and gusts", "Solar radiation"]], margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.52, 5.4, 2.31, 1.33, fill=WHITE, radius=0.1,
      paras=[P(R("Plus history", 13, True, NAVY), after=2),
             P(R("1–3 h changes and rain in the last 1, 6 and 24 h", 13))], anchor=MSO_ANCHOR.MIDDLE, margin=0.1)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 3.3, 1.6, 2.6, 5.25, fill=DNAVY, radius=0.05)
text(s, 3.45, 1.7, 2.3, 0.4, [P(R("Pipeline", 16, True, "F7C873"))], margin=0.02)
for j, tx in enumerate(["Clean: gaps, duplicates, outliers", "Engineer 38 features",
                        "Rank features (4 methods)", "XGBoost classifier"]):
    y = 2.2 + j * 1.13
    circle(s, 3.45, y + 0.12, 0.45, str(j + 1), "F7C873", 14, fc=DNAVY)
    text(s, 4.0, y, 1.8, 0.7, [P(R(tx, 14, False, WHITE))], anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
outs = [(GREEN, "Intensity class", "No Rain, Light, Moderate or Heavy"),
        (BLUE, "Class probabilities", "Confidence for all four classes"),
        (GOLD, "Practical advice", "e.g. postpone pesticide spraying"),
        (PURPLE, "Explanation", "SHAP: which parameters drove it")]
for j, (color, head, body) in enumerate(outs):
    y = 1.6 + j * 1.34
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.25, y, 3.2, 1.2, fill=TINT[color], radius=0.08)
    text(s, 6.4, y + 0.08, 2.95, 0.4, [P(R(head, 15, True, color))], margin=0.02)
    text(s, 6.4, y + 0.5, 2.95, 0.6, [P(R(body, 14))], margin=0.02)
line(s, 2.97, 4.22, 3.28, 4.22, NAVY, 2.25)
line(s, 5.92, 4.22, 6.23, 4.22, NAVY, 2.25)

# ---- 8 Proposed work perspectives ----------------------------------------------------------
page += 1
s = new_slide("PROPOSED WORK PERSPECTIVES", page,
              "Who uses the prediction and what they get from it.")
pp = [
    ("1", GREEN, "Farmer", "Plan spraying, irrigation and harvest around the expected rain intensity.",
     "Spray, irrigate or wait"),
    ("2", RED, "Disaster-management cell", "Get an early flag for hours likely to bring heavy rain.",
     "Heavy-rain alert"),
    ("3", BLUE, "Water board", "Anticipate inflow to tanks and reservoirs from rainfall intensity.",
     "Inflow planning"),
    ("4", PURPLE, "Researcher", "See which parameters drive intensity, through SHAP explanations.",
     "Feature insight"),
]
for i, (n, color, head, body, out) in enumerate(pp):
    col, row = i % 2, i // 2
    card(s, 0.4 + col * 4.6, 1.1 + row * 2.95, 4.45, 2.75, color, head, body, badge=n, hsize=16, bsize=15,
         foot=("Output:", out), foot_h=0.6)

# ---- 9 Methodology & meteorological parameters -------------------------------------------
page += 1
s = new_slide("METHODOLOGY & METEOROLOGICAL PARAMETERS", page,
              "Left: the six steps we follow. Right: the hourly parameters we download from Open-Meteo "
              "(ERA5) for Tirupati. Precipitation is only used to make the label; it is never an input.")
meth = [("Data collection", "Hourly ERA5, Tirupati, 2018–2025"),
        ("Pre-processing", "Fill gaps, drop duplicates, clip outliers"),
        ("Feature engineering", "Changes, rain history, time of day"),
        ("Labelling", "Rain rate into 4 intensity classes"),
        ("Model training", "DT, SVM, RF and XGBoost"),
        ("Evaluation & app", "Test, cross-validate, deploy")]
for j, (head, body) in enumerate(meth):
    y = 1.05 + j * 0.97
    col = NAVY if j < 4 else GREEN
    if j < 5:
        line(s, 0.65, y + 0.62, 0.65, y + 1.09, "A6B8C8", 1.5, arrow=False)
    circle(s, 0.4, y + 0.12, 0.5, str(j + 1), col, 15)
    text(s, 1.0, y, 2.6, 0.38, [P(R(head, 14, True, col))], margin=0.02)
    text(s, 1.0, y + 0.36, 2.6, 0.55, [P(R(body, 12))], margin=0.02)
params = [["Parameter", "Unit", "Why it matters"],
          ["Temperature", "°C", "Drops when rain cools the air"],
          ["Relative humidity", "%", "Moist air is needed for rain"],
          ["Dew point", "°C", "Close to temperature = saturated"],
          ["Sea-level pressure", "hPa", "Falling pressure: unsettled weather"],
          ["Cloud cover (total)", "%", "No cloud, no rain"],
          ["Low / mid / high cloud", "%", "Thick low cloud brings rain"],
          ["Wind speed", "km/h", "Storm systems are windy"],
          ["Wind direction", "°", "Shows the monsoon flow"],
          ["Wind gusts", "km/h", "Gusts come with storms"],
          ["Solar radiation", "W/m²", "Low under rain clouds"],
          ["Vapour pressure deficit", "kPa", "Low when air is near saturation"],
          ["Precipitation", "mm/h", "Target only: used to make the label"]]
table(s, 3.75, 1.05, 5.75, [1.95, 0.65, 3.15], params, size=11, row_h=0.43, highlight={12: TINT[GOLD]})

# ---- 10 Rainfall occurrence & intensity prediction ----------------------------------------
page += 1
s = new_slide("RAINFALL OCCURRENCE & INTENSITY PREDICTION", page,
              "Occurrence asks IF it rains (0.1 mm/h or more). Intensity asks HOW HEAVILY. One 4-class model "
              "answers both: the chance of rain is the sum of the three rain-class probabilities.")
text(s, 0.4, 0.95, 9.05, 0.45, [P(R("One model, two questions: will it rain this hour, and how heavily?", 14,
                                     False, GREY, italic=True))], anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.45, 1.5, 9.0, 0.55, fill=TINT[NAVY], radius=0.2,
      paras=[P(R("Occurrence:  ", 14, True, NAVY), R("No Rain  vs  Rain (0.1 mm/h or more)", 14),
               align=PP_ALIGN.CENTER)], margin=0.03)
segs = [("No Rain", "< 0.1", "7F8C8D", 1.6), ("Light", "0.1 – 2.5", BLUE, 2.45),
        ("Moderate", "2.5 – 7.6", GOLD, 2.45), ("Heavy", "> 7.6", RED, 2.45)]
x = 0.45
for name, rate, color, w in segs:
    shape(s, MSO_SHAPE.RECTANGLE, x, 2.25, w, 0.75, fill=color, line=WHITE, line_w=1.5,
          paras=[P(R(name, 15, True, WHITE), align=PP_ALIGN.CENTER)], margin=0.02)
    text(s, x, 3.05, w, 0.32, [P(R(rate + " mm/h", 12, False, GREY), align=PP_ALIGN.CENTER)], margin=0)
    x += w
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 2.05, 3.45, 7.4, 0.55, fill=TINT[RED], radius=0.2,
      paras=[P(R("Intensity:  ", 14, True, RED), R("how heavily it rains, in AMS rain-rate classes", 14),
               align=PP_ALIGN.CENTER)], margin=0.03)
cards = [(NAVY, "Occurrence", "Chance of rain = P(Light) + P(Moderate) + P(Heavy).",
          ("Example:", "No Rain 30% means a 70% chance of rain.")),
         (RED, "Intensity", "Predicted class = the class with the highest probability.",
          ("Example:", "Light 20%, Moderate 45%, Heavy 5% gives Moderate.")),
         (GREEN, "Why one model", "Both answers come from the same probabilities, so they never conflict.",
          ("Also:", "only one model to train, test and explain."))]
for i, (color, head, body, foot) in enumerate(cards):
    card(s, 0.4 + i * 3.07, 4.3, 2.9, 2.55, color, head, body, hsize=16, bsize=14, foot=foot, foot_h=0.85)

# ---- 11 Machine learning algorithms -------------------------------------------------------
page += 1
s = new_slide("MACHINE LEARNING ALGORITHMS", page,
              "Four algorithms, from a single tree to a boosted ensemble. Decision Tree is the simple "
              "baseline; XGBoost is our main model because it handles imbalanced, non-linear tabular data well.")
ml = [["Algorithm", "How it works", "Strength", "Limitation"],
      ["Decision Tree (CART)", "Splits the data with yes/no questions on one feature at a time",
       "Easy to read and explain", "Overfits; unstable"],
      ["Support Vector Machine", "RBF kernel finds the widest boundary between classes",
       "Good with many features", "Slow on 70,000 rows"],
      ["Random Forest", "Hundreds of trees on random samples; majority vote",
       "Robust, less overfitting", "Large model; slower to predict"],
      ["XGBoost", "Trees built one after another; each fixes the last one's errors",
       "Accurate; handles imbalance; regularised", "More settings to tune"]]
table(s, 0.4, 1.1, 9.05, [1.75, 3.1, 2.2, 2.0], ml, size=13, row_h=0.88, highlight={4: TINT[GREEN]})
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 5.75, 9.05, 1.1, fill=DNAVY, radius=0.08)
text(s, 0.6, 5.8, 8.65, 1.0, [
    P(R("Why XGBoost as the main model: ", 14, True, "F7C873"),
      R("weather data is tabular and non-linear, and heavy rain is rare. Boosted trees learn these "
        "interactions well, and SHAP can explain each prediction.", 14, False, WHITE))],
  anchor=MSO_ANCHOR.MIDDLE, margin=0.02)

# ---- 12 System architecture -----------------------------------------------------------------
page += 1
s = new_slide("SYSTEM ARCHITECTURE", page,
              "Data flows left to right: download, prepare, train and evaluate, then serve in the app. "
              "Files on disk connect the stages.")


def tier(x, y, w, h, color, head, lines, size=13):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill=TINT[color], line=color, line_w=1.25, radius=0.05)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 0.5, fill=color, radius=0.2,
          paras=[P(R(head, 13, True, WHITE), align=PP_ALIGN.CENTER)], margin=0.03)
    text(s, x + 0.08, y + 0.6, w - 0.16, h - 0.68, [P(R("•  " + tx, size), after=4) for tx in lines], margin=0.02)


tier(0.4, 1.1, 1.75, 3.0, NAVY, "Data source", ["Open-Meteo API", "ERA5 hourly, Tirupati", "2018–2025"])
tier(2.45, 1.1, 2.15, 3.0, TEAL, "Preparation", ["Clean and interpolate", "Clip outliers",
                                               "38 features", "4 intensity labels"])
tier(4.9, 1.1, 2.1, 3.0, GOLD, "Modelling", ["Feature ranking", "80/20 stratified split",
                                           "DT, SVM, RF, XGBoost", "5-fold CV"])
tier(7.3, 1.1, 2.15, 3.0, PURPLE, "Application", ["Streamlit web app", "Weather sliders",
                                                "Class + probability", "Advice"])
tier(4.9, 4.55, 2.1, 2.35, BLUE, "Saved artifacts", ["Trained model", "Metrics, figures", "Feature ranking"], size=12)
tier(7.3, 4.55, 2.15, 2.35, GREEN, "Explainability", ["SHAP for heavy rain", "Feature importance",
                                                    "Confusion matrix"], size=12)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 4.55, 4.2, 2.35, fill="F2F2F2", radius=0.06)
text(s, 0.6, 4.7, 3.85, 2.1, [
    P(R("Key design rules", 15, True, NAVY), after=6),
    P(R("•  Current-hour rain is never an input", 14), after=5),
    P(R("•  Scaling fitted on training data only", 14), after=5),
    P(R("•  Models judged on unseen test data only", 14))], margin=0.02)
line(s, 2.17, 2.5, 2.43, 2.5, NAVY, 2)
line(s, 4.62, 2.5, 4.88, 2.5, NAVY, 2)
line(s, 7.02, 2.5, 7.28, 2.5, NAVY, 2)
line(s, 5.95, 4.12, 5.95, 4.53, NAVY, 2)
line(s, 8.37, 4.12, 8.37, 4.53, NAVY, 2)

# ---- 13 Hardware & software requirements --------------------------------------------------
page += 1
s = new_slide("HARDWARE & SOFTWARE REQUIREMENTS", page,
              "The project runs on an ordinary laptop: no GPU is needed. The data is about 38 MB and the "
              "trained model about 21 MB. Internet is needed only to download the data and install libraries.")
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 1.1, 3.6, 5.75, fill=TINT[NAVY], radius=0.04)
text(s, 0.6, 1.2, 3.2, 0.45, [P(R("Hardware", 17, True, NAVY))], margin=0.02)
hw = [("Processor", "Intel Core i5 / AMD Ryzen 5 or better"),
      ("RAM", "8 GB minimum, 16 GB recommended"),
      ("Storage", "2 GB free (data, model, libraries)"),
      ("GPU", "Not required; trains on the CPU"),
      ("Internet", "To download data and install libraries"),
      ("Display", "Any screen with a web browser")]
for j, (head, body) in enumerate(hw):
    y = 1.75 + j * 0.85
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.55, y, 3.3, 0.75, fill=WHITE, radius=0.12)
    text(s, 0.68, y + 0.04, 3.1, 0.3, [P(R(head, 13, True, NAVY))], margin=0.02)
    text(s, 0.68, y + 0.34, 3.1, 0.38, [P(R(body, 12))], margin=0.02)
text(s, 4.25, 1.2, 5.2, 0.45, [P(R("Software", 17, True, GREEN))], margin=0.02)
sw = [["Component", "Used for"],
      ["Windows 10/11, Linux or macOS", "Operating system"],
      ["Python 3.11+ (tested on 3.13)", "Programming language"],
      ["pandas, NumPy", "Loading and cleaning data"],
      ["scikit-learn", "DT, SVM, RF, splits, metrics"],
      ["XGBoost", "Main classifier"],
      ["SHAP", "Explaining predictions"],
      ["Matplotlib, Seaborn", "Charts and figures"],
      ["Streamlit", "Web app"],
      ["Open-Meteo API (ERA5)", "Weather data, free, no key"],
      ["VS Code, Git, pytest", "Editing, versioning, testing"]]
table(s, 4.25, 1.75, 5.2, [2.75, 2.45], sw, head_color=GREEN, size=12, row_h=0.465)

# ---- 14 Algorithms & decision logic --------------------------------------------------------
page += 1
s = new_slide("ALGORITHMS & DECISION LOGIC", page,
              "Four classifiers will be trained on the same 38 features and compared. Because 'No Rain' is "
              "most hours, plain accuracy alone can mislead, so we will also use macro F1 and per-class recall, "
              "and compare against a model that always says 'No Rain'.")
alg = [
    ("1", NAVY, "Read the weather", "Current hour plus changes over the last 1–3 h."),
    ("2", TEAL, "Build 38 features", "Same steps as training; no current-hour rain."),
    ("3", PURPLE, "Score 4 classes", "Model gives a probability for each class."),
    ("4", GREEN, "Pick and advise", "Highest probability wins; show matching advice."),
]
for i, (n, color, head, body) in enumerate(alg):
    y = 1.1 + i * 1.18
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, y, 4.3, 1.05, fill=TINT[color], radius=0.08)
    circle(s, 0.55, y + 0.27, 0.5, n, color, 16)
    text(s, 1.2, y + 0.08, 3.4, 0.4, [P(R(head, 15, True, color))], margin=0.02)
    text(s, 1.2, y + 0.48, 3.4, 0.52, [P(R(body, 14))], margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4, 5.85, 4.3, 1.0, fill=DNAVY, radius=0.08)
text(s, 0.55, 5.9, 4.0, 0.9, [
    P(R("Decision: ", 14, True, "F7C873"),
      R("the model gives a probability for each class (softmax); the class with the highest probability "
        "is the prediction.", 14, False, WHITE))], anchor=MSO_ANCHOR.MIDDLE, margin=0.02)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 4.95, 1.1, 4.5, 5.75, fill="F7F9FC", radius=0.04)
text(s, 5.1, 1.2, 4.2, 0.4, [P(R("How the models will be evaluated", 15, True, NAVY))], margin=0.02)
ev = [
    (NAVY, "80/20 stratified split", "Same class mix in training and test sets."),
    (TEAL, "5-fold cross-validation", "Checks the score is stable, not luck."),
    (GOLD, "Accuracy and macro F1", "Macro F1 gives rare Heavy rain equal weight."),
    (RED, "Confusion matrix", "Shows which classes get mixed up."),
    (PURPLE, "Majority baseline", "Must beat always saying 'No Rain'."),
]
for j, (color, head, body) in enumerate(ev):
    y = 1.72 + j * 1.0
    circle(s, 5.12, y + 0.17, 0.45, "✓", color, 14, SYM_FONT)
    text(s, 5.72, y, 3.6, 0.38, [P(R(head, 14, True, color))], margin=0.02)
    text(s, 5.72, y + 0.38, 3.6, 0.5, [P(R(body, 13))], margin=0.02)

# ---- 14 Algorithm flowchart ----------------------------------------------------------------
page += 1
s = new_slide("ALGORITHM FLOWCHART", page,
              "Left column prepares the data; right column trains, checks and serves the model. "
              "If the best model is not good enough on both test and cross-validation, we tune and retrain.")
FS = 12
AX, AW = 0.45, 2.55
NX1, NW = 3.25, 1.55
BX, BW = 5.05, 2.55
NX2 = 7.85


def step(x, y, w, h, label, color=NAVY, kind=MSO_SHAPE.ROUNDED_RECTANGLE, fill=None, fc=INK, bold=False):
    return shape(s, kind, x, y, w, h, fill=fill or TINT[color], line=color, line_w=1.25,
                 paras=[P(R(label, FS, bold, fc), align=PP_ALIGN.CENTER)], margin=0.05, radius=0.15)


def lbl(x, y, tx, color):
    text(s, x, y, 0.5, 0.25, [P(R(tx, 11, True, color))], margin=0)


ya = [1.1, 1.8, 2.75, 4.05, 5.1]
step(AX + 0.5, ya[0], AW - 1.0, 0.45, "Start", GREEN, MSO_SHAPE.OVAL, fill=GREEN, fc=WHITE, bold=True)
step(AX, ya[1], AW, 0.7, "Fetch 8 years of hourly ERA5 weather")
step(AX, ya[2], AW, 1.0, "Missing or invalid values?", GOLD, MSO_SHAPE.DIAMOND)
step(AX, ya[3], AW, 0.75, "Engineer 38 features; label 4 intensity classes")
step(AX, ya[4], AW, 0.75, "Rank features with 4 methods")
cxa = AX + AW / 2
line(s, cxa, ya[0] + 0.45, cxa, ya[1])
line(s, cxa, ya[1] + 0.7, cxa, ya[2])
line(s, cxa, ya[2] + 1.0, cxa, ya[3])
lbl(cxa + 0.08, ya[2] + 1.03, "No", GREEN)
line(s, cxa, ya[3] + 0.75, cxa, ya[4])
step(NX1, ya[2] + 0.1, NW, 0.8, "Interpolate in time; clip outliers", GOLD)
line(s, AX + AW, ya[2] + 0.5, NX1, ya[2] + 0.5, GOLD)
lbl(AX + AW + 0.03, ya[2] + 0.22, "Yes", GOLD)
line(s, NX1 + NW / 2, ya[2] + 0.9, NX1 + NW / 2, ya[3] + 0.375, GOLD, arrow=False)   # back into main path
line(s, NX1 + NW / 2, ya[3] + 0.375, AX + AW, ya[3] + 0.375, GOLD)
jx = 4.9
line(s, AX + AW, ya[4] + 0.375, jx, ya[4] + 0.375, GREY, arrow=False)
line(s, jx, ya[4] + 0.375, jx, 0.95, GREY, arrow=False)
line(s, jx, 0.95, BX + BW / 2, 0.95, GREY, arrow=False)
yb = [1.1, 2.0, 2.9, 4.15, 5.05, 6.1]
cxb = BX + BW / 2
line(s, cxb, 0.95, cxb, yb[0])
step(BX, yb[0], BW, 0.65, "Split 80/20, stratified by class")
step(BX, yb[1], BW, 0.65, "Train DT, SVM, RF and XGBoost")
step(BX, yb[2], BW, 1.0, "Best model good on test and CV?", GOLD, MSO_SHAPE.DIAMOND)
step(BX, yb[3], BW, 0.65, "Save model; explain with SHAP")
step(BX, yb[4], BW, 0.75, "App predicts class, probability and advice", GREEN)
step(BX + 0.5, yb[5], BW - 1.0, 0.45, "End", RED, MSO_SHAPE.OVAL, fill=RED, fc=WHITE, bold=True)
line(s, cxb, yb[0] + 0.65, cxb, yb[1])
line(s, cxb, yb[1] + 0.65, cxb, yb[2])
line(s, cxb, yb[2] + 1.0, cxb, yb[3])
lbl(cxb + 0.08, yb[2] + 1.02, "Yes", GREEN)
line(s, cxb, yb[3] + 0.65, cxb, yb[4])
line(s, cxb, yb[4] + 0.75, cxb, yb[5])
step(NX2, yb[2] + 0.1, 1.6, 0.8, "Tune hyper-parameters", RED)
line(s, BX + BW, yb[2] + 0.5, NX2, yb[2] + 0.5, RED)
lbl(BX + BW + 0.03, yb[2] + 0.22, "No", RED)
line(s, NX2 + 0.8, yb[2] + 0.1, NX2 + 0.8, yb[1] + 0.325, RED, arrow=False)        # loop back to training
line(s, NX2 + 0.8, yb[1] + 0.325, BX + BW, yb[1] + 0.325, RED)

# ---- 15 Future work ------------------------------------------------------------------------
page += 1
s = new_slide("FUTURE WORK PROPOSALS", page,
              "Heavy rain is rare (113 hours in 8 years), so items 1-3 make sure the model learns it. "
              "Items 4-5 make the system more trustworthy and easier to use.")
fw = [
    (RED, "Class-imbalance handling", "Class weights, or SMOTE on the training set only.",
     ("Why:", "raise Heavy-class recall.")),
    (GOLD, "Hyper-parameter tuning", "RandomizedSearchCV or Optuna for XGBoost.",
     ("Why:", "find the best settings.")),
    (NAVY, "More stations", "Add Chittoor, Chennai and Nellore data.",
     ("Why:", "more heavy-rain examples.")),
    (PURPLE, "Time-based test split", "Train on 2018–2023, test on 2024–2025.",
     ("Why:", "proves it works on new years.")),
    (GREEN, "Live mode", "Fetch the current hour's weather from the Open-Meteo forecast API.",
     ("Why:", "no manual input needed.")),
]
for i, (color, head, body, foot) in enumerate(fw):
    col, row = i % 3, i // 3
    card(s, 0.4 + col * 3.07, 1.1 + row * 2.95, 2.9, 2.75, color, head, body, badge=str(i + 1), foot=foot)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.4 + 2 * 3.07, 1.1 + 2.95, 2.9, 2.75, fill=DNAVY, radius=0.06)
text(s, 6.69, 4.2, 2.6, 2.5, [
    P(R("Key challenge", 16, True, "F7C873"), after=6),
    P(R("Heavy rain is rare: only 113 of about 70,000 hours, so the model has few examples to "
        "learn it from.", 14, False, WHITE))], margin=0.02)

# ---- 16 Thank you --------------------------------------------------------------------------
page += 1
s = prs.slides.add_slide(LAYOUT)
text(s, 0.75, 2.2, 8.5, 1.2, [P(R("THANK YOU", 44, True, MAGENTA, "Georgia"), align=PP_ALIGN.CENTER)],
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.75, 3.4, 8.5, 0.6, [P(R("Questions & Suggestions", 22, True, CYAN), align=PP_ALIGN.CENTER)],
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.75, 4.6, 8.5, 0.9, [
    P(R("Machine Learning-Based Rainfall Intensity Prediction using Meteorological Parameters", 14, True, NAVY),
      align=PP_ALIGN.CENTER),
    P(R("Batch No: 11  |  Dept. of CSE, S. V. College of Engineering, Tirupati", 13, False, GREY),
      align=PP_ALIGN.CENTER)], anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.38, 7.1, 1.15, 0.25, [P(R(f"Pg. {page}", 9, False, "7F7F7F", "Calibri"), align=PP_ALIGN.RIGHT)],
     anchor=MSO_ANCHOR.MIDDLE, margin=0.02, name="Page number")
s.notes_slide.notes_text_frame.text = "Thank the panel and invite questions."

prs.core_properties.title = "Rainfall Intensity Prediction - First Review"
prs.core_properties.author = "Batch 11, Dept. of CSE, SVCE Tirupati"
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
