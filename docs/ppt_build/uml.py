"""Draws the four UML diagrams for the review deck -> outputs/uml_*.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Circle, Rectangle

OUT = Path(__file__).resolve().parents[2] / "outputs"
INK, TEAL, MIST, AMBER, GREY = "#16283A", "#1F7A8C", "#EEF4F8", "#F2A541", "#5A6B7B"
W, H = 12.1, 5.4


def canvas(h=H):
    fig, ax = plt.subplots(figsize=(W, h), dpi=200)
    ax.set_xlim(0, W); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.05, facecolor="white"); plt.close(fig)


def arrow(ax, x1, y1, x2, y2, text=None, dashed=False, head=True, color=INK, toff=0.12, fs=10):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>" if head else "-", color=color, lw=1.3,
                                linestyle="--" if dashed else "-", shrinkA=0, shrinkB=0))
    if text:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + toff, text, ha="center", va="bottom", fontsize=fs, color=INK,
                bbox=dict(fc="white", ec="none", pad=1.5))


def actor(ax, x, y, name):
    ax.add_patch(Circle((x, y + 0.75), 0.16, fill=False, lw=1.6, ec=INK))
    ax.plot([x, x], [y + 0.59, y + 0.15], color=INK, lw=1.6)
    ax.plot([x - 0.28, x + 0.28], [y + 0.45, y + 0.45], color=INK, lw=1.6)
    ax.plot([x, x - 0.22], [y + 0.15, y - 0.2], color=INK, lw=1.6)
    ax.plot([x, x + 0.22], [y + 0.15, y - 0.2], color=INK, lw=1.6)
    ax.text(x, y - 0.35, name, ha="center", va="top", fontsize=12, fontweight="bold", color=INK)


# ----------------------------------------------------------------------------- use case
def use_case():
    fig, ax = canvas(6.4)
    ax.add_patch(FancyBboxPatch((2.6, 0.15), 6.9, 6.1, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=MIST, ec=GREY, lw=1.2))
    ax.text(6.05, 5.95, "Rainfall Intensity Prediction System", ha="center", fontsize=13, fontweight="bold", color=INK)
    user_cases = ["Use live mode", "Enter weather parameters", "Predict rainfall intensity",
                  "View probabilities & next hours", "View advice & charts"]
    uys = [5.2, 4.2, 3.2, 2.1, 1.0]
    dev_cases = ["Collect weather data", "Pre-process data", "Select features", "Train & evaluate models"]
    dys = [5.2, 3.8, 2.4, 1.0]
    for y, t in zip(uys, user_cases):
        ax.add_patch(Ellipse((4.45, y), 3.3, 0.72, fc="white", ec=TEAL, lw=1.6))
        ax.text(4.45, y, t, ha="center", va="center", fontsize=11, color=INK)
    for y, t in zip(dys, dev_cases):
        ax.add_patch(Ellipse((7.75, y), 3.2, 0.72, fc="white", ec=AMBER, lw=1.6))
        ax.text(7.75, y, t, ha="center", va="center", fontsize=11, color=INK)
    actor(ax, 1.2, 2.4, "User")
    actor(ax, 10.9, 2.6, "Admin")
    for y in uys:
        ax.plot([1.5, 2.8], [2.85, y], color=GREY, lw=1)
    for y in dys:
        ax.plot([10.6, 9.35], [3.05, y], color=GREY, lw=1)
    # external system actor: Open-Meteo API (serves the live data and the training data)
    ax.add_patch(FancyBboxPatch((0.25, 4.85), 1.95, 0.75, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=INK, lw=1.4))
    ax.text(1.22, 5.4, "<<system>>", ha="center", va="center", fontsize=8.5, color=GREY)
    ax.text(1.22, 5.08, "Open-Meteo API", ha="center", va="center", fontsize=11, fontweight="bold", color=INK)
    ax.plot([2.2, 2.8], [5.2, 5.2], color=GREY, lw=1)
    ax.plot([2.2, 2.45, 2.45, 7.75, 7.75], [5.5, 5.5, 5.75, 5.75, 5.56], color=GREY, lw=1)
    arrow(ax, 4.45, 4.84, 4.45, 4.56, dashed=True)
    ax.text(4.55, 4.70, "<<extend>>", fontsize=9, color=GREY, va="center")
    arrow(ax, 4.45, 3.84, 4.45, 3.56, dashed=True)
    ax.text(4.55, 3.70, "<<include>>", fontsize=9, color=GREY, va="center")
    save(fig, "uml_use_case.png")


# ----------------------------------------------------------------------------- class
def class_diagram():
    fig, ax = canvas()

    def cls(x, y, w, name, attrs, ops):
        lh = 0.27
        h_attr, h_ops = lh * len(attrs) + 0.12, lh * len(ops) + 0.12
        top = y
        ax.add_patch(Rectangle((x, top - 0.42), w, 0.42, fc=TEAL, ec=INK, lw=1.2))
        ax.text(x + w / 2, top - 0.21, name, ha="center", va="center", fontsize=12, fontweight="bold", color="white")
        ax.add_patch(Rectangle((x, top - 0.42 - h_attr), w, h_attr, fc="white", ec=INK, lw=1.2))
        for i, a in enumerate(attrs):
            ax.text(x + 0.1, top - 0.42 - 0.06 - lh * (i + 0.5), a, va="center", fontsize=9.5, color=INK)
        yo = top - 0.42 - h_attr
        ax.add_patch(Rectangle((x, yo - h_ops), w, h_ops, fc=MIST, ec=INK, lw=1.2))
        for i, o in enumerate(ops):
            ax.text(x + 0.1, yo - 0.06 - lh * (i + 0.5), o, va="center", fontsize=9.5, color=INK)
        return yo - h_ops

    b1 = cls(0.1, 5.3, 2.75, "WeatherDataFetcher", ["- api_url: str", "- latitude, longitude: float",
             "- hourly_vars: list"], ["+ fetch(): DataFrame", "+ save_csv(path)"])
    b2 = cls(3.15, 5.3, 2.75, "Preprocessor", ["- class_bins: list", "- clip_quantiles: tuple"],
             ["+ clean(df): DataFrame", "+ add_features(df)", "+ intensity_class(mm): int"])
    b3 = cls(6.2, 5.3, 2.75, "FeatureSelector", ["- n_selected: int = 20", "- ranking: DataFrame"],
             ["+ rank(X, y)", "+ select(): list"])
    b4 = cls(9.25, 5.3, 2.75, "ModelTrainer", ["- models: dict", "- results: DataFrame"],
             ["+ train(X, y)", "+ evaluate(X, y): dict", "+ save_best()"])
    b5 = cls(3.15, 2.35, 2.75, "XGBoostModel", ["- n_estimators = 800", "- max_depth = 7",
             "- learning_rate = 0.05"], ["+ fit(X, y)", "+ predict_proba(x)"])
    b6 = cls(6.2, 2.35, 2.75, "PredictionApp", ["- model: XGBoostModel", "- mode: manual | live"],
             ["+ manual_inputs()", "+ live_inputs()", "+ show_prediction()"])
    b8 = cls(0.1, 2.35, 2.75, "LiveWeatherClient", ["- api_url: forecast API", "- past_days = 2",
             "- forecast_days = 2"], ["+ fetch_hourly(): DataFrame", "+ build_features(df)"])
    b7 = cls(9.25, 2.35, 2.75, "Evaluator", ["- metrics: dict"],
             ["+ confusion_matrix()", "+ shap_explain()"])
    # associations (top row: data flow)
    for x1, x2, lbl in [(2.85, 3.15, "uses"), (5.9, 6.2, "uses"), (8.95, 9.25, "uses")]:
        arrow(ax, x1, 4.6, x2, 4.6, None)
    arrow(ax, 10.6, b4, 10.6, 2.35)                              # trainer -> evaluator
    ax.text(10.7, (b4 + 2.35) / 2, "uses", fontsize=10, va="center", color=INK)
    arrow(ax, 9.25, b4 + 0.05 if False else 3.25, 4.53, 2.38, None)  # trainer -> xgb
    ax.text(7.2, 2.95, "trains", fontsize=10, color=INK, rotation=-11)
    arrow(ax, 6.2, 1.6, 5.9, 1.6, None)                          # app -> xgb
    # live client reuses the preprocessor's add_features()
    arrow(ax, 2.4, 2.35, 3.6, b2)
    ax.text(3.2, 2.85, "uses add_features()", fontsize=10, color=INK, va="center")
    # app -> live client (routed below the boxes)
    ax.plot([7.2, 7.2, 1.47], [b6, 0.08, 0.08], color=INK, lw=1.3)
    arrow(ax, 1.47, 0.08, 1.47, b8)
    ax.text(4.5, 0.13, "live mode", fontsize=10, color=INK, ha="center", va="bottom",
            bbox=dict(fc="white", ec="none", pad=1))
    save(fig, "uml_class.png")


# ----------------------------------------------------------------------------- sequence
def sequence():
    fig, ax = canvas(6.6)
    parts = ["User", "Streamlit UI", "Open-Meteo API", "Preprocessor", "XGBoost Model"]
    xs = [1.0, 3.5, 6.0, 8.5, 11.0]
    for x, p in zip(xs, parts):
        ax.add_patch(FancyBboxPatch((x - 0.95, 5.95), 1.9, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=INK if p in ("User", "Open-Meteo API") else TEAL, ec=INK))
        ax.text(x, 6.2, p, ha="center", va="center", fontsize=11, fontweight="bold", color="white")
        ax.plot([x, x], [0.1, 5.95], color=GREY, lw=1, linestyle="--")
    # alt fragment: manual or live input
    top, mid, bot = 5.75, 4.95, 3.15
    ax.add_patch(Rectangle((0.3, bot), 6.65, top - bot, fill=False, ec=INK, lw=1.2))
    ax.add_patch(Polygon([(0.3, top), (1.0, top), (1.0, top - 0.2), (0.9, top - 0.3), (0.3, top - 0.3)],
                         fc=MIST, ec=INK, lw=1))
    ax.text(0.38, top - 0.15, "alt", fontsize=10, fontweight="bold", va="center", color=INK)
    ax.text(1.1, top - 0.15, "[manual mode]", fontsize=9.5, va="center", color=GREY)
    ax.plot([0.3, 6.95], [mid, mid], color=INK, lw=1, linestyle=(0, (4, 3)))
    ax.text(1.1, mid - 0.17, "[live mode]", fontsize=9.5, va="center", color=GREY)
    arrow(ax, xs[0], 5.2, xs[1], 5.2, "1: move weather sliders", toff=0.05)
    arrow(ax, xs[0], 4.45, xs[1], 4.45, "1: select Live mode", toff=0.05)
    arrow(ax, xs[1], 3.95, xs[2], 3.95, "2: GET hourly weather", toff=0.05)
    arrow(ax, xs[2], 3.4, xs[1], 3.4, "3: past 2 + next 2 days", dashed=True, toff=0.05)
    msgs = [(1, 3, "4: build features (add_features)", False, 2.6), (3, 1, "5: 38-feature vector", True, 2.05),
            (1, 4, "6: predict_proba(features)", False, 1.5), (4, 1, "7: class probabilities", True, 0.95),
            (1, 0, "8: class, confidence, advice, next hours", True, 0.4)]
    for a, b, t, ret, y in msgs:
        arrow(ax, xs[a], y, xs[b], y, t, dashed=ret, toff=0.05)
    save(fig, "uml_sequence.png")


# ----------------------------------------------------------------------------- activity
def activity():
    fig, ax = canvas(6.6)

    def node(x, y, t, w=2.0, h=0.62, fc=TEAL):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
                                    fc=fc, ec=INK, lw=1))
        ax.text(x, y, t, ha="center", va="center", fontsize=10.5, color="white" if fc != AMBER else INK,
                fontweight="bold")

    def diamond(x, y, t):
        ax.add_patch(Polygon([(x, y + 0.55), (x + 0.85, y), (x, y - 0.55), (x - 0.85, y)], fc=AMBER, ec=INK))
        ax.text(x, y, t, ha="center", va="center", fontsize=10, fontweight="bold", color=INK)

    y1, y2, y3, y4 = 5.9, 4.25, 2.5, 0.75
    # row 1 (left -> right)
    ax.add_patch(Circle((0.35, y1), 0.17, fc=INK))
    r1 = [(1.75, "Fetch hourly\nweather data"), (4.15, "Clean &\ninterpolate"), (6.55, "Engineer\nfeatures"),
          (8.95, "Create intensity\nclasses")]
    arrow(ax, 0.52, y1, 0.75, y1)
    for i, (x, t) in enumerate(r1):
        node(x, y1, t)
        if i < len(r1) - 1: arrow(ax, x + 1.0, y1, r1[i + 1][0] - 1.0, y1)
    # down to row 2 (right -> left)
    arrow(ax, 8.95, y1 - 0.31, 8.95, y2 + 0.32)
    r2 = [(8.95, "Rank & select\nfeatures"), (6.55, "Train DT, SVM,\nRF, XGBoost"), (4.15, "Evaluate on\ntest set")]
    for i, (x, t) in enumerate(r2):
        node(x, y2, t)
        if i < len(r2) - 1: arrow(ax, x - 1.0, y2, r2[i + 1][0] + 1.0, y2)
    dx = 1.75
    diamond(dx, y2, "Best\nmodel?")
    arrow(ax, 3.15, y2, 2.6, y2)
    ax.plot([dx, dx], [y2 + 0.55, y2 + 0.75], color=INK, lw=1.3); ax.plot([dx, 6.55], [y2 + 0.75, y2 + 0.75], color=INK, lw=1.3)
    arrow(ax, 6.55, y2 + 0.75, 6.55, y2 + 0.32)
    ax.text(3.0, y2 + 0.81, "no: tune hyper-parameters", fontsize=9.5, color=INK)
    arrow(ax, dx, y2 - 0.55, dx, y3 + 0.32)
    ax.text(dx + 0.1, y2 - 0.85, "yes", fontsize=9.5, color=INK)
    # row 3: save model, then choose the input mode in the app
    node(dx, y3, "Save XGBoost\nmodel")
    arrow(ax, dx + 1.0, y3, 3.3, y3)
    diamond(4.15, y3, "Live\nmode?")
    arrow(ax, 5.0, y3, 5.55, y3)
    ax.text(5.07, y3 + 0.07, "yes", fontsize=9.5, color=INK)
    node(6.55, y3, "Fetch live data\n(Open-Meteo)", w=2.0)
    arrow(ax, 4.15, y3 - 0.55, 4.15, y4 + 0.32)
    ax.text(4.25, y3 - 0.85, "no", fontsize=9.5, color=INK)
    # row 4: manual input, predict, show
    node(4.15, y4, "User enters\nweather (sliders)")
    node(6.55, y4, "Build features\n& predict", fc=AMBER)
    node(8.95, y4, "Show result\n& next hours")
    arrow(ax, 5.15, y4, 5.55, y4)
    arrow(ax, 6.55, y3 - 0.31, 6.55, y4 + 0.32)
    arrow(ax, 7.55, y4, 7.95, y4)
    arrow(ax, 9.95, y4, 10.55, y4)
    ax.add_patch(Circle((10.75, y4), 0.2, fc="white", ec=INK, lw=1.5))
    ax.add_patch(Circle((10.75, y4), 0.12, fc=INK))
    save(fig, "uml_activity.png")


def architecture():
    fig, ax = canvas()

    def box(x, y, w, h, title, sub, fc=TEAL, tc="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=INK, lw=1))
        ax.text(x + w / 2, y + h - 0.22, title, ha="center", va="top", fontsize=11, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + 0.15, sub, ha="center", va="bottom", fontsize=8.8, color=tc, linespacing=1.3)

    # layer labels
    for y, t in [(4.3, "Data layer"), (2.55, "Model layer"), (0.7, "Presentation")]:
        ax.text(0.05, y, t, rotation=90, ha="left", va="center", fontsize=10, color=GREY, fontweight="bold")
    # data layer
    box(0.45, 3.65, 2.4, 1.4, "Open-Meteo API", "ERA5 reanalysis\nhourly, Tirupati\n2018-2025", fc=INK)
    box(3.35, 3.65, 2.4, 1.4, "Pre-processing", "duplicates, interpolation,\noutlier clipping")
    box(6.25, 3.65, 2.4, 1.4, "Feature engineering", "tendencies, cyclic time,\nrain history (38 features)")
    box(9.15, 3.65, 2.4, 1.4, "Target creation", "mm/h -> No Rain, Light,\nModerate, Heavy")
    for x in [2.85, 5.75, 8.65]:
        arrow(ax, x, 4.35, x + 0.5, 4.35)
    # model layer
    box(9.15, 1.85, 2.4, 1.4, "Feature selection", "corr, MI, RF, XGB\nimportance -> rank")
    box(6.25, 1.85, 2.4, 1.4, "Model training", "XGBoost, DT, SVM, RF\n80/20 stratified split", fc=AMBER, tc=INK)
    box(3.35, 1.85, 2.4, 1.4, "Evaluation", "accuracy, P, R, F1,\nconfusion matrix, CV, SHAP")
    box(0.45, 1.85, 2.4, 1.4, "Saved model", "xgb_model.json\nmeta.json", fc=INK)
    arrow(ax, 10.35, 3.65, 10.35, 3.25)
    for x in [9.15, 6.25, 3.35]:
        arrow(ax, x, 2.55, x - 0.5, 2.55)
    # presentation layer
    box(3.35, 0.05, 5.3, 1.3, "Streamlit web application", "input: sliders, or live weather from the Open-Meteo forecast API\noutput: class, probabilities, advice, next hours")
    arrow(ax, 1.65, 1.85, 1.65, 0.7, head=False); arrow(ax, 1.65, 0.7, 3.35, 0.7)
    actor(ax, 10.4, 0.45, "")
    ax.text(10.75, 0.7, "User", fontsize=11, fontweight="bold", color=INK, va="center")
    arrow(ax, 10.05, 0.85, 8.65, 0.85); arrow(ax, 8.65, 0.45, 10.05, 0.45)
    save(fig, "architecture.png")


if __name__ == "__main__":
    use_case(); class_diagram(); sequence(); activity(); architecture()
    print("saved 4 UML diagrams to", OUT)

