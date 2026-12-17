"""Step-by-step explanation of the project as a PDF.
Run from the project root:  python docs/explainer_build/build_explainer.py
Numbers come from outputs/metrics.json, models/meta.json and outputs/feature_ranking.csv.
"""
import json
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs"
PDF = ROOT / "docs" / "Rainfall_Project_Step_by_Step.pdf"
META = json.load(open(ROOT / "models" / "meta.json"))
MET = json.load(open(OUT / "metrics.json"))
RANK = pd.read_csv(OUT / "feature_ranking.csv", index_col=0)
pct = lambda v: f"{v * 100:.2f}%"

# ---- fonts and styles ---------------------------------------------------------------------
F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("Body", F + "calibri.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", F + "calibrib.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", F + "calibrii.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", F + "calibriz.ttf"))
pdfmetrics.registerFont(TTFont("Mono", F + "consola.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402

registerFontFamily("Body", normal="Body", bold="Body-B", italic="Body-I", boldItalic="Body-BI")

NAVY, TEAL, GREEN, RED, GOLD = (colors.HexColor(h) for h in ("#1F4E79", "#17A589", "#1E8449", "#C0392B", "#D68910"))
TINT, GREYLINE, INK, MUTED = (colors.HexColor(h) for h in ("#EBF5FB", "#C9D6E0", "#222222", "#5A6B7B"))

st = {
    "title": ParagraphStyle("title", fontName="Body-B", fontSize=26, leading=31, textColor=NAVY, alignment=TA_CENTER),
    "subtitle": ParagraphStyle("subtitle", fontName="Body", fontSize=14, leading=19, textColor=MUTED, alignment=TA_CENTER),
    "center": ParagraphStyle("center", fontName="Body", fontSize=12, leading=17, textColor=INK, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", fontName="Body-B", fontSize=19, leading=24, textColor=NAVY, spaceBefore=4, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Body-B", fontSize=13.5, leading=18, textColor=TEAL, spaceBefore=10, spaceAfter=4),
    "p": ParagraphStyle("p", fontName="Body", fontSize=11, leading=15.5, textColor=INK, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName="Body", fontSize=11, leading=15, textColor=INK, leftIndent=14,
                             bulletIndent=3, spaceAfter=3),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=9.5, leading=12.5, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Body-B", fontSize=9.5, leading=12.5, textColor=colors.white),
    "caption": ParagraphStyle("caption", fontName="Body-I", fontSize=9.5, leading=12, textColor=MUTED,
                              alignment=TA_CENTER, spaceAfter=8),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=9.5, leading=13, textColor=INK, leftIndent=8),
    "box": ParagraphStyle("box", fontName="Body", fontSize=10.5, leading=14.5, textColor=INK),
}
W = A4[0] - 4 * cm   # usable width

story = []
P = lambda text, s="p": story.append(Paragraph(text, st[s]))


def bullets(items):
    for t in items:
        story.append(Paragraph(t, st["bullet"], bulletText="•"))


def table(header, rows, widths, highlight_row=None):
    data = [[Paragraph(h, st["cellb"]) for h in header]] + \
           [[Paragraph(str(c), st["cell"]) for c in r] for r in rows]
    t = Table(data, colWidths=[w * W for w in widths], repeatRows=1)
    style = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.5, GREYLINE),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4),
             ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F6F9FC")))
    if highlight_row is not None:
        style.append(("BACKGROUND", (0, highlight_row + 1), (-1, highlight_row + 1), colors.HexColor("#EAFAF1")))
    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(Spacer(1, 8))


def box(text, color=TINT, border=NAVY):
    t = Table([[Paragraph(text, st["box"])]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), color), ("BOX", (0, 0), (-1, -1), 0.8, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    story.append(t)
    story.append(Spacer(1, 8))


def code(text):
    lines = [Paragraph(l.replace(" ", "&nbsp;").replace("<", "&lt;") or "&nbsp;", st["code"]) for l in text.split("\n")]
    t = Table([[lines]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F3F3F3")),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story.append(t)
    story.append(Spacer(1, 8))


def figure(name, caption, width_frac=0.8, max_h=11 * cm):
    w_px, h_px = PILImage.open(OUT / name).size
    w = W * width_frac
    h = w * h_px / w_px
    if h > max_h:
        h, w = max_h, max_h * w_px / h_px
    story.append(KeepTogether([Image(str(OUT / name), width=w, height=h), Paragraph(caption, st["caption"])]))


def step(n, title, file=None):
    story.append(CondPageBreak(6 * cm))
    head = f"Step {n}. {title}"
    P(head, "h1")
    if file:
        P(f"<font color='#5A6B7B'>Code: <font name='Mono'>{file}</font></font>")


# ---- numbers ------------------------------------------------------------------------------
ALL = {r["model"]: r for r in MET["comparison"] if r["features"] == "All"}
SEL = {r["model"]: r for r in MET["comparison"] if r["features"] == "Selected"}
REP = MET["xgb_report"]
ACC, CV = pct(META["test_accuracy"]), f"{META['cv_accuracy_mean'] * 100:.2f}%"
CVSD = f"{META['cv_accuracy_std'] * 100:.2f}%"
BASE = pct(META["baseline_accuracy"])
err_cut = (META["test_accuracy"] - META["baseline_accuracy"]) / (1 - META["baseline_accuracy"])
HEAVY_N = int(REP["Heavy"]["support"])
HEAVY_HIT = round(REP["Heavy"]["recall"] * HEAVY_N)
TEST_N = int(sum(REP[c]["support"] for c in META["class_names"]))

# ================================================================== cover
story += [Spacer(1, 3.2 * cm)]
P("Machine Learning-Based Rainfall Intensity Prediction using Meteorological Parameters", "title")
story.append(Spacer(1, 10))
P("The project explained step by step", "subtitle")
story.append(Spacer(1, 2.2 * cm))
for name, roll in [("S. Meghana", "23BFA05418"), ("J. Janaki", "24BFA05L36"),
                   ("V. Yagna Sri", "23BFA05448"), ("T. Jyothsna Priya", "23BFA05438")]:
    P(f"<b>{name}</b> ({roll})", "center")
story.append(Spacer(1, 1.2 * cm))
P("Batch No. 11  |  Academic Year 2026–27", "center")
P("Department of Computer Science and Engineering", "center")
P("S. V. College of Engineering (Autonomous), Tirupati", "center")
story.append(Spacer(1, 2.5 * cm))
box(f"<b>In one sentence:</b> given the weather in an hour at Tirupati and the hours just before it, the system "
    f"predicts <b>how heavily it is raining</b> in that hour (No Rain, Light, Moderate or Heavy), with "
    f"<b>{ACC}</b> accuracy on {TEST_N:,} test hours it never saw during training.")
story.append(PageBreak())

# ================================================================== overview
P("The project at a glance", "h1")
P("<b>The problem.</b> Most machine-learning rainfall studies, including our base paper (Pathan et al., "
  "IEEE Access, 2025), only answer <i>will it rain?</i> But a farmer, a flood-control cell or a water board "
  "needs to know <i>how much</i>: light rain helps crops, while heavy rain causes waterlogging and flash floods.")
P("<b>Our answer.</b> We predict rainfall <b>intensity</b>, the rain rate in mm per hour, as one of four classes. "
  "We use 8 years of hourly weather data, build 38 features, compare four classifiers and pick XGBoost. "
  "SHAP explains the predictions, and a Streamlit web app lets anyone try the model, either with sliders or "
  "with <b>live weather</b> fetched automatically from the free Open-Meteo forecast API.")
P("The whole project is a pipeline of steps. Each step reads the previous step's output from disk:", "p")
table(["Step", "What happens", "Code", "Produces"], [
    ["1", "Set up the Python environment", "requirements.txt", "venv/ with all libraries"],
    ["2", "Download 8 years of hourly weather", "src/fetch_data.py", "data/raw_weather_hourly.csv"],
    ["3", "Clean the data", "src/preprocess.py", "gap-free, outlier-clipped data"],
    ["4", "Turn rain amounts into 4 intensity classes", "src/preprocess.py", "the target column"],
    ["5", "Engineer 38 features", "src/preprocess.py", "data/clean_weather_hourly.csv"],
    ["6", "Explore the data", "src/train.py", "figures 01–03"],
    ["7", "Rank the features", "src/train.py", "outputs/feature_ranking.csv"],
    ["8", "Split the data and train 4 models", "src/train.py", "trained models"],
    ["9", "Evaluate and compare", "src/train.py", "metrics.json, figures 04–06"],
    ["10", "Explain the model with SHAP", "src/train.py", "figure 07"],
    ["11", "Use the model in the web app", "app.py", "browser app"],
    ["12", "Predict from live weather", "src/live.py", "current hour + next 6 hours"],
], [0.07, 0.4, 0.2, 0.33])
figure("architecture.png", "Figure 1. System architecture", 1.0, 8 * cm)

# ================================================================== steps
step(1, "Set up the environment", "requirements.txt")
P("All the code is Python. A <b>virtual environment</b> (venv) keeps this project's libraries separate from "
  "other projects on the same computer, so versions never clash.")
code("git clone https://github.com/sahithiroy/rainfall-intensity-prediction.git\n"
     "cd rainfall-intensity-prediction\n"
     "python -m venv venv\n"
     "venv\\Scripts\\Activate.ps1      # Windows; on macOS/Linux: source venv/bin/activate\n"
     "pip install -r requirements.txt")
table(["Library", "Used for"], [
    ["pandas, NumPy", "Loading, cleaning and transforming the data tables"],
    ["scikit-learn", "Train/test split, scaling, Decision Tree, SVM, Random Forest, metrics, cross-validation"],
    ["XGBoost", "The main classifier"],
    ["SHAP", "Explaining individual predictions"],
    ["Matplotlib, Seaborn", "All the figures"],
    ["Streamlit", "The web app"],
    ["pytest", "Automated tests of the pipeline"],
], [0.28, 0.72])

step(2, "Collect the data", "src/fetch_data.py")
P("We download hourly weather for Tirupati (13.63° N, 79.42° E) from the <b>Open-Meteo Historical Weather API</b>. "
  "It serves <b>ERA5</b>, the reanalysis dataset from the European Centre for Medium-Range Weather Forecasts "
  "(ECMWF) that climate researchers use worldwide. It is free and needs no API key.")
bullets([
    "<b>Period:</b> 1 January 2018 to 31 December 2025, one row per hour: 70,128 rows.",
    "<b>13 weather parameters:</b> temperature, relative humidity, dew point, sea-level pressure, total, low, mid "
    "and high cloud cover, wind speed, wind gusts, wind direction, solar (shortwave) radiation and "
    "vapour-pressure deficit.",
    "<b>Precipitation</b> (mm of rain in the hour) is downloaded too. It becomes the answer the model learns to "
    "predict (Step 4); it is never an input.",
])
box("<b>Why ERA5 and not IMD station data?</b> IMD station data can't be freely downloaded hour by hour. ERA5 is "
    "hourly, has no gaps in coverage, keeps the same variables across all years, and is the reference "
    "dataset in climate research.")

step(3, "Clean the data", "src/preprocess.py")
P("Real data always has problems. Before any modelling, the pre-processing script fixes them:")
table(["Problem", "What we do", "Why"], [
    ["Duplicate timestamps", "Remove them and sort by time", "Each hour must appear exactly once"],
    ["Impossible values (e.g. humidity above 100%)", "Mark them as missing", "Wrong values are worse than missing ones"],
    ["Missing values", "Interpolate from the neighbouring hours (up to 3 hours in a row); fill anything longer "
                       "with the median", "Weather changes smoothly hour to hour, so neighbours are the best guess"],
    ["Extreme outliers", "Clip each input to its 0.5th–99.5th percentile", "Stops a few freak readings distorting the model"],
], [0.28, 0.42, 0.30])
box("<b>Rule:</b> the rain amount itself is <b>never</b> clipped. Heavy-rain hours are rare but real, and they "
    "are exactly what we want to detect.", colors.HexColor("#FDEDEC"), RED)

step(4, "Create the target: four intensity classes", "src/preprocess.py")
P("The model needs a label for every hour. We convert the rain rate (mm per hour) into four classes using the "
  "standard rain-rate categories of the American Meteorological Society (AMS) Glossary of Meteorology:")
counts = {"No Rain": 58529, "Light": 10700, "Moderate": 762, "Heavy": 113}
total = sum(counts.values())
table(["Class", "Name", "Rain rate", "Meaning", "Hours", "Share"], [
    ["0", "No Rain", "below 0.1 mm/h", "Dry", f"{counts['No Rain']:,}", f"{counts['No Rain'] / total:.1%}"],
    ["1", "Light", "0.1 to 2.5 mm/h", "Drizzle, light showers", f"{counts['Light']:,}", f"{counts['Light'] / total:.1%}"],
    ["2", "Moderate", "2.5 to 7.6 mm/h", "Steady rain, puddles", f"{counts['Moderate']:,}", f"{counts['Moderate'] / total:.1%}"],
    ["3", "Heavy", "above 7.6 mm/h", "Downpour, flood risk", f"{counts['Heavy']:,}", f"{counts['Heavy'] / total:.2%}"],
], [0.08, 0.14, 0.2, 0.28, 0.15, 0.15])
P("The data is <b>heavily imbalanced</b>: most hours are dry, and there are only 113 heavy-rain hours in 8 years. "
  "This shapes how we evaluate the model (Step 9).")
figure("01_class_distribution.png", "Figure 2. Number of hours in each intensity class", 0.62)

step(5, "Engineer the features", "src/preprocess.py")
P("The 13 raw parameters are turned into <b>38 features</b> that carry more information. Each group has a reason:")
table(["Feature group", "Examples", "Why it helps"], [
    ["Raw weather", "humidity, pressure, cloud layers, wind, radiation", "The basic physical state of the atmosphere"],
    ["Cyclic time", "hour_sin, hour_cos, month_sin, month_cos",
     "Hour 23 is next to hour 0, and December next to January; sine and cosine encode that closeness"],
    ["Cyclic wind direction", "wind_dir_sin, wind_dir_cos", "359° and 1° are almost the same direction"],
    ["Moisture", "dew_point_depression = temperature − dew point", "A small gap means saturated air, so rain is likely"],
    ["Tendencies", "pressure change over 1 h and 3 h, humidity change, temperature change",
     "Falling pressure, rising humidity and cooling air signal approaching rain"],
    ["Previous hour", "humidity_prev1h, cloud_cover_prev1h", "Short-term memory of the weather"],
    ["Rain history", "rain in the previous 1, 2, 3 hours; total in the last 6 and 24 hours",
     "Rain events last several hours (persistence)"],
], [0.2, 0.38, 0.42])
box("<b>The most important rule in the project: no data leakage.</b> The rain of the hour being predicted is "
    "<b>never</b> an input. Every rain-history feature is shifted back by at least one hour, so it uses only rain "
    "that a rain gauge has <i>already measured</i> at prediction time. This keeps the accuracy honest.",
    colors.HexColor("#FDEDEC"), RED)
P("All of this is one function, <font name='Mono'>add_features()</font>. Training and the app's live mode "
  "(Step 12) both call it, so live predictions get exactly the same features the model was trained on.")
P(f"Rows at the very start of the series (where the 24-hour history isn't available yet) are dropped. The final "
  f"dataset has <b>{META['n_hours']:,} hours × 38 features</b>, saved as <font name='Mono'>data/clean_weather_hourly.csv</font>.")

step(6, "Explore the data", "src/train.py")
P("Before modelling, we look at how each feature relates to rainfall. As in the base paper, we compute the "
  "<b>Pearson correlation</b> of every feature with the rain rate.")
figure("02_correlation_with_rainfall.png", "Figure 3. Correlation of each feature with the rain rate", 0.62, 12 * cm)
P("Rain history (previous hours, last 6 and 24 hours), mid and low cloud cover and dew point have the strongest "
  "positive links with rain. The strongest negative links are a temperature rise over the last hour, a large "
  "temperature–dew point gap and a high vapour-pressure deficit: rain comes with cooling, saturated air. All "
  "correlations are moderate (the strongest is about 0.47), which is why non-linear models are needed.")

step(7, "Rank the features", "src/train.py")
P("Correlation only sees straight-line relationships, so we rank the features with <b>four methods</b> and "
  "average their ranks. A feature that all four methods rate highly is reliably useful.")
bullets([
    "<b>|Pearson correlation|</b> with the rain rate (linear relationships)",
    "<b>Mutual information</b> (any relationship, including non-linear ones)",
    "<b>Random Forest importance</b> (how much each feature reduces impurity in the trees)",
    "<b>XGBoost gain importance</b> (how much each feature improves the boosted trees)",
])
top = RANK.sort_values("avg_rank").head(10)
table(["Rank", "Feature", "Average rank"],
      [[i + 1, f, f"{r:.2f}"] for i, (f, r) in enumerate(top["avg_rank"].items())], [0.12, 0.58, 0.30])
P(f"We trained every model twice: on all 38 features and on the top 20. All 38 gave slightly better accuracy "
  f"for every model (XGBoost {pct(ALL['XGBoost']['accuracy'])} vs {pct(SEL['XGBoost']['accuracy'])}), so the "
  f"final model uses all 38. The base paper found the same thing: features that look weak alone can still help.")

step(8, "Split the data and train four models", "src/train.py")
P("<b>Train/test split.</b> 80% of the hours train the models; the other 20% are locked away for testing. The split is "
  "<b>stratified</b>, so each class keeps the same share in both parts, and uses a fixed random seed (42) "
  "so the results are reproducible.")
P("<b>Scaling.</b> SVM is sensitive to feature scales, so a StandardScaler is fitted on the training data only and "
  "applied to both parts. Tree models don't need scaling.")
table(["Model", "Settings", "How it works in one line"], [
    ["Decision Tree (CART)", "max depth 12", "One tree of yes/no questions on the features"],
    ["SVM", "RBF kernel, C = 10, trained on a 15,000-row sample",
     "Finds the widest boundary between classes; training cost grows with rows², hence the sample"],
    ["Random Forest", "400 trees", "Many independent trees on random subsets; they vote"],
    ["XGBoost", "800 trees, max depth 7, learning rate 0.05, subsample 0.9, column sample 0.8",
     "Trees built one after another, each correcting the errors of the ones before"],
], [0.22, 0.36, 0.42])
P("How XGBoost works", "h2")
bullets([
    "<b>Boosting:</b> the first tree makes a rough prediction. Each new tree is trained on the remaining errors "
    "(gradients) of all the trees so far. The final prediction adds up all 800 trees.",
    "<b>Objective</b> = loss + regularisation: Obj = Σ l(y<sub>i</sub>, ŷ<sub>i</sub>) + Σ Ω(f<sub>k</sub>), "
    "with Ω(f) = γT + ½λ||w||<super>2</super>. The loss rewards accuracy; the second term penalises trees with "
    "many leaves (T) or large leaf weights (w), which limits overfitting.",
    "<b>Four classes:</b> the multi:softprob objective builds trees for every class and uses softmax to turn their "
    "scores into four probabilities that add up to 1. The predicted class is the one with the highest probability.",
    "<b>Why it beats Random Forest here:</b> a forest averages independent trees, which reduces variance. Boosting "
    "also reduces bias by focusing on the hard cases, which here are the rainy hours.",
])

step(9, "Evaluate and compare the models", "src/train.py")
P(f"All results below are on the <b>{TEST_N:,} test hours</b> that no model saw during training.")
order = ["Decision Tree", "SVM", "Random Forest", "XGBoost"]
table(["Model", "Accuracy", "Weighted precision", "Weighted F1", "Macro F1"],
      [[m, pct(ALL[m]["accuracy"]), f"{ALL[m]['precision_w']:.3f}", f"{ALL[m]['f1_w']:.3f}", f"{ALL[m]['f1_macro']:.3f}"]
       for m in order], [0.28, 0.18, 0.2, 0.17, 0.17], highlight_row=3)
figure("05_model_comparison.png", "Figure 4. Model comparison on the test set", 0.9)
P("Reading the results", "h2")
bullets([
    f"<b>XGBoost wins</b> with {ACC} test accuracy and the best macro F1.",
    f"<b>It's stable:</b> 5-fold cross-validation on the training data gives {CV} ± {CVSD}, so the test score is "
    f"not a lucky split.",
    f"<b>Baseline:</b> a useless rule that always says \"No Rain\" already scores {BASE}, because most hours are dry. "
    f"XGBoost removes <b>{err_cut:.0%}</b> of that rule's errors.",
    "<b>Why macro F1 matters:</b> accuracy is dominated by the dry hours. Macro F1 averages the F1 score of all four "
    "classes equally, so it shows how well the rare rain classes are handled.",
])
table(["Class", "Precision", "Recall", "F1", "Test hours"],
      [[c, f"{REP[c]['precision']:.3f}", f"{REP[c]['recall']:.3f}", f"{REP[c]['f1-score']:.3f}", f"{int(REP[c]['support']):,}"]
       for c in META["class_names"]], [0.28, 0.18, 0.18, 0.18, 0.18])
figure("06_xgb_confusion_matrix.png", "Figure 5. XGBoost confusion matrix (rows: true class, columns: predicted)", 0.6)
box(f"<b>Honest weakness.</b> The model is excellent at telling dry hours from rainy ones, but it often "
    f"underestimates how hard it rains. It caught only {HEAVY_HIT} of the {HEAVY_N} heavy-rain test hours; most of "
    f"the rest were predicted as Moderate. Heavy rain is simply rare (113 hours in 8 years). The future-work steps "
    f"target this.", colors.HexColor("#FFF8E7"), GOLD)

story.append(CondPageBreak(13 * cm))
step(10, "Explain the model with SHAP", "src/train.py")
P("A good prediction isn't enough; we also want to know <i>why</i> the model made it. <b>SHAP</b> (SHapley Additive "
  "exPlanations) measures how much each feature pushed a prediction up or down.")
figure("07_shap_heavy_rain.png", "Figure 6. SHAP summary for the Heavy class", 0.72, 12 * cm)
P("How to read it: each dot is one test hour. Dots to the right pushed the prediction <b>towards Heavy</b>. "
  "Red dots mean a high feature value, blue a low one. Heavy rain in the previous hour, a <b>drop</b> in "
  "temperature over the last hour (blue dots on the right of temperature_2m_chg1h), thick low cloud and strong "
  "wind gusts all push towards Heavy, which matches the physics of a downpour.")
figure("04_xgb_feature_importance.png", "Figure 7. XGBoost feature importance (gain)", 0.6, 11 * cm)

step(11, "Use the model in the web app", "app.py")
code("streamlit run app.py          # opens http://localhost:8501")
P("The app loads the saved model (<font name='Mono'>models/xgb_model.json</font>). At the top of the sidebar, "
  "<b>Input mode</b> chooses <b>Manual (sliders)</b>, the default, or <b>Live (Open-Meteo)</b> (Step 12). "
  "In manual mode you set the month, "
  "hour and the weather sliders (humidity, temperature, dew point, pressure, cloud layers, wind, radiation and "
  "recent rain). An optional <b>Recent changes</b> section sets the 1-hour and 3-hour change in pressure, humidity "
  "and temperature. The page shows:")
bullets(["the predicted class with an icon and its confidence",
         "a bar chart of the probability of all four classes",
         "practical advice, for example \"postpone pesticide spraying\" for light rain",
         "all the evaluation figures"])
_k = len(story)
P("Quick test values (the README has the full table):", "h2")
table(["Try", "Key settings", "Expected"], [
    ["Dry summer afternoon", "May, 14:00, humidity 30%, 38 °C, cloud 10%, radiation 850, no recent rain", "No Rain, 100%"],
    ["Cloudy monsoon evening", "August, 18:00, humidity 85%, cloud 95%, 0.3 mm rain last hour", "Light, 97%"],
    ["Wet December night", "December, 02:00, humidity 94%, pressure 1001, 9 mm last hour, 30 mm last 6 h", "Moderate, 99%"],
    ["Heavy July night + recent changes", "July, 02:00, humidity 93%, 3.1 mm last hour; humidity +5/+8, "
                                         "temperature −1/−2, pressure −0.5/−1.5", "Heavy, 88%"],
], [0.24, 0.56, 0.2])
story[_k:] = [KeepTogether(story[_k:])]   # keep the heading and table on one page

step(12, "Predict from live weather", "src/live.py")
P("Typing in weather values is fine for testing, but a farmer wants the prediction for <i>right now</i>. Choose "
  "<b>Input mode → Live (Open-Meteo)</b> and the app fills in the current weather by itself.")
bullets([
    "<b>Where the data comes from:</b> the <b>Open-Meteo Forecast API</b>, from the same provider as the training data. "
    "It's <b>free</b>, needs <b>no API key or sign-up</b>, and returns the same 13 variables the model was trained on.",
    "<b>What is downloaded:</b> the last 2 days and the next 2 days, hour by hour, in Indian time (IST). The past hours "
    "give real values for \"rain in the last 24 hours\" and \"pressure change over 3 hours\", where manual mode "
    "assumes \"no change\".",
    "<b>Same features as training:</b> the data goes through the same light cleaning and the same "
    "<font name='Mono'>add_features()</font> function from Step 5.",
    "<b>What you see:</b> the prediction for the current hour; a table for the <b>next 6 hours</b> (class, confidence, "
    "chance of rain = 100% − P(No Rain)); and the live values the model used, next to Open-Meteo's own rain estimate.",
    "<b>Practical details:</b> results are cached for 15 minutes, and a <b>Refresh</b> button fetches new data. "
    "Without internet the app shows a clear message, and manual mode still works.",
])
figure("uml_sequence.png", "Figure 8. Sequence diagram: manual and live input (alt fragment), then prediction", 1.0, 9 * cm)
table(["Live run", "Values received", "Prediction"], [
    ["17 Dec 2026, 18:00 IST", "humidity 66%, 26.1 °C, high cloud 70%, low cloud 9%, no rain in the last 24 h",
     "No Rain, 100% (next 6 hours: No Rain)"],
], [0.22, 0.5, 0.28])
box("<b>Be careful with the next 6 hours.</b> For future hours the inputs are Open-Meteo's <i>forecast</i>, not "
    "measurements, so those predictions are less certain than the current hour's. The app says so under the table.",
    colors.HexColor("#FFF8E7"), GOLD)
P("Two tests check live mode without needing internet. One confirms that live features match the training "
  "features. The other runs the whole app in live mode with a stored copy of an API response.")

# ================================================================== viva
story.append(CondPageBreak(8 * cm))
P("Questions examiners usually ask", "h1")
qa = [
    ("Isn't using the previous hour's rain cheating?",
     "No. When we predict hour <i>t</i>, the rain of hour <i>t</i>−1 has already been measured. This is standard in "
     "short-term forecasting (nowcasting). The current hour's rain is never an input, and with weather alone "
     "(no rain history) the model still reaches about 91.3%."),
    ("Why report macro F1 as well as accuracy?",
     f"Because {BASE} of the test set is dry, a model that always says \"No Rain\" scores {BASE}. Macro F1 treats all "
     "four classes equally, so it reveals how well the rare classes are handled."),
    ("Why not 96% accuracy?",
     "Accuracy levels off at about 92–93%. The remaining errors sit on the blurry line between trace and light "
     "rain (0.1 mm/h) and in the rare Heavy class. The only ways we found to reach 96% are data-leakage mistakes "
     "(using same-hour information, oversampling before the split, or quoting training accuracy), and an "
     "examiner would spot each of them."),
    ("How does this improve on the base paper?",
     "The base paper predicts rain / no rain from daily data with up to 11 features, at 67–83% accuracy. We predict "
     f"four intensity classes from hourly data with 38 features, at {ACC}, and add SHAP explanations and a web app."),
    ("Why Open-Meteo for live mode, and not OpenWeather or an AI chatbot?",
     "Open-Meteo returns exactly the variables the model was trained on (including low, mid and high cloud and "
     "solar radiation), from the same provider as the training data, for free with no key. OpenWeather's free API "
     "lacks some of these inputs. A chatbot such as ChatGPT can't be trained on our 70,000 hours or tested with "
     "accuracy and F1, so XGBoost stays the predictor."),
    ("Why was SVM trained on a sample?",
     "SVM training time grows roughly with the square of the number of rows. 15,000 rows gives nearly the same "
     "accuracy in a fraction of the time."),
]
for q, a in qa:
    story.append(KeepTogether([Paragraph(f"<b>Q: {q}</b>", st["p"]), Paragraph(a, st["p"]), Spacer(1, 4)]))

P("What comes next", "h1")
bullets([
    "<b>Class-imbalance handling:</b> class weights, or SMOTE on the training set only, to raise Heavy-class recall.",
    "<b>Hyper-parameter tuning</b> with RandomizedSearchCV or Optuna.",
    "<b>More stations</b> (Chittoor, Chennai, Nellore) to collect more heavy-rain examples.",
    "<b>Time-based test split</b> (train 2018–2023, test 2024–2025) to prove the model works on unseen years.",
    "<b>Check the live outlook:</b> compare the next-6-hours predictions with the rain that actually fell, over a "
    "full monsoon season.",
])


# ---- page decoration ----------------------------------------------------------------------
def on_page(c, doc):
    if doc.page == 1:
        return
    c.saveState()
    c.setFont("Body", 8.5)
    c.setFillColor(MUTED)
    c.drawString(2 * cm, 1.2 * cm, "Rainfall Intensity Prediction: step-by-step explanation  |  Batch 11, Dept. of CSE")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    c.restoreState()


doc = SimpleDocTemplate(str(PDF), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                        bottomMargin=2 * cm, title="Rainfall Intensity Prediction: Step-by-Step Explanation",
                        author="Batch 11, Dept. of CSE, SVCE Tirupati")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("saved", PDF)
