"""Draws the four UML diagrams for the review deck -> outputs/uml_*.png"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Circle, Rectangle

OUT = Path(__file__).resolve().parents[2] / "outputs"
INK, TEAL, MIST, AMBER, GREY = "#16283A", "#1F7A8C", "#EEF4F8", "#F2A541", "#5A6B7B"
W, H = 12.1, 5.4


def canvas():
    fig, ax = plt.subplots(figsize=(W, H), dpi=200)
    ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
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
    fig, ax = canvas()
    ax.add_patch(FancyBboxPatch((2.6, 0.15), 6.9, 5.1, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=MIST, ec=GREY, lw=1.2))
    ax.text(6.05, 5.0, "Rainfall Intensity Prediction System", ha="center", fontsize=13, fontweight="bold", color=INK)
    user_cases = ["Enter weather parameters", "Predict rainfall intensity", "View class probabilities",
                  "View advice & charts"]
    dev_cases = ["Collect weather data", "Pre-process data", "Select features",
                 "Train & evaluate models"]
    ys = [4.25, 3.2, 2.15, 1.05]
    for y, t in zip(ys, user_cases):
        ax.add_patch(Ellipse((4.45, y), 3.2, 0.72, fc="white", ec=TEAL, lw=1.6))
        ax.text(4.45, y, t, ha="center", va="center", fontsize=11, color=INK)
    for y, t in zip(ys, dev_cases):
        ax.add_patch(Ellipse((7.7, y), 3.2, 0.72, fc="white", ec=AMBER, lw=1.6))
        ax.text(7.7, y, t, ha="center", va="center", fontsize=11, color=INK)
    actor(ax, 1.2, 2.5, "User")
    actor(ax, 10.9, 2.5, "Admin")
    for y in ys:
        ax.plot([1.5, 2.85], [2.95, y], color=GREY, lw=1)
        ax.plot([10.6, 9.3], [2.95, y], color=GREY, lw=1)
    arrow(ax, 4.45, 3.89, 4.45, 3.56, dashed=True)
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
             ["+ clean(df): DataFrame", "+ engineer_features(df)", "+ intensity_class(mm): int"])
    b3 = cls(6.2, 5.3, 2.75, "FeatureSelector", ["- n_selected: int = 20", "- ranking: DataFrame"],
             ["+ rank(X, y)", "+ select(): list"])
    b4 = cls(9.25, 5.3, 2.75, "ModelTrainer", ["- models: dict", "- results: DataFrame"],
             ["+ train(X, y)", "+ evaluate(X, y): dict", "+ save_best()"])
    b5 = cls(3.15, 2.35, 2.75, "XGBoostModel", ["- n_estimators = 800", "- max_depth = 7",
             "- learning_rate = 0.05"], ["+ fit(X, y)", "+ predict_proba(x)"])
    b6 = cls(6.2, 2.35, 2.75, "PredictionApp", ["- model: XGBoostModel", "- features: list"],
             ["+ read_inputs()", "+ show_prediction()"])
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
    save(fig, "uml_class.png")


# ----------------------------------------------------------------------------- sequence
def sequence():
    fig, ax = canvas()
    parts = ["User", "Streamlit UI", "Preprocessor", "XGBoost Model", "Result View"]
    xs = [1.0, 3.5, 6.0, 8.5, 11.0]
    for x, p in zip(xs, parts):
        ax.add_patch(FancyBboxPatch((x - 0.95, 4.75), 1.9, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=TEAL if p != "User" else INK, ec=INK))
        ax.text(x, 5.0, p, ha="center", va="center", fontsize=11, fontweight="bold", color="white")
        ax.plot([x, x], [0.1, 4.75], color=GREY, lw=1, linestyle="--")
    msgs = [(0, 1, "1: enter weather values", False), (1, 2, "2: build feature vector", False),
            (2, 2, "3: derive features", False), (2, 3, "4: predict_proba(features)", False),
            (3, 2, "5: class probabilities", True), (2, 1, "6: intensity class", True),
            (1, 4, "7: render class, confidence, advice", False), (4, 0, "8: display prediction", True)]
    y = 4.35
    for a, b, t, ret in msgs:
        if a == b:
            x = xs[a]
            ax.plot([x, x + 0.6, x + 0.6], [y, y, y - 0.25], color=INK, lw=1.2)
            arrow(ax, x + 0.6, y - 0.25, x + 0.02, y - 0.25)
            ax.text(x + 0.7, y - 0.12, t, fontsize=10, va="center", color=INK,
                    bbox=dict(fc="white", ec="none", pad=1.5))
            y -= 0.7; continue
        arrow(ax, xs[a], y, xs[b], y, t, dashed=ret, toff=0.05)
        y -= 0.5
    save(fig, "uml_sequence.png")


# ----------------------------------------------------------------------------- activity
def activity():
    fig, ax = canvas()

    def node(x, y, t, w=2.0, h=0.62, fc=TEAL):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
                                    fc=fc, ec=INK, lw=1))
        ax.text(x, y, t, ha="center", va="center", fontsize=10.5, color="white" if fc != AMBER else INK,
                fontweight="bold")

    # row 1 (left -> right)
    ax.add_patch(Circle((0.35, 4.4), 0.17, fc=INK))
    r1 = [(1.75, "Fetch hourly\nweather data"), (4.15, "Clean &\ninterpolate"), (6.55, "Engineer\nfeatures"),
          (8.95, "Create intensity\nclasses")]
    arrow(ax, 0.52, 4.4, 0.75, 4.4)
    for i, (x, t) in enumerate(r1):
        node(x, 4.4, t)
        if i < len(r1) - 1: arrow(ax, x + 1.0, 4.4, r1[i + 1][0] - 1.0, 4.4)
    # down to row 2 (right -> left)
    arrow(ax, 8.95, 4.09, 8.95, 3.06)
    r2 = [(8.95, "Rank & select\nfeatures"), (6.55, "Train DT, SVM,\nRF, XGBoost"), (4.15, "Evaluate on\ntest set")]
    for i, (x, t) in enumerate(r2):
        node(x, 2.75, t)
        if i < len(r2) - 1: arrow(ax, x - 1.0, 2.75, r2[i + 1][0] + 1.0, 2.75)
    # decision
    dx, dy = 1.75, 2.75
    ax.add_patch(Polygon([(dx, dy + 0.55), (dx + 0.85, dy), (dx, dy - 0.55), (dx - 0.85, dy)], fc=AMBER, ec=INK))
    ax.text(dx, dy, "Best\nmodel?", ha="center", va="center", fontsize=10, fontweight="bold", color=INK)
    arrow(ax, 3.15, 2.75, 2.6, 2.75)
    # no -> back to training (loop over the top of row 2)
    ax.plot([dx, dx], [dy + 0.55, 3.5], color=INK, lw=1.3); ax.plot([dx, 6.55], [3.5, 3.5], color=INK, lw=1.3)
    arrow(ax, 6.55, 3.5, 6.55, 3.07)
    ax.text(3.0, 3.56, "no: tune hyper-parameters", fontsize=9.5, color=INK)
    # yes -> row 3
    arrow(ax, dx, dy - 0.55, dx, 1.42)
    ax.text(dx + 0.1, 1.75, "yes", fontsize=9.5, color=INK)
    r3 = [(1.75, "Save XGBoost\nmodel"), (4.15, "User enters\nweather (app)"), (6.55, "Predict\nintensity"),
          (8.95, "Show class\n& advice")]
    for i, (x, t) in enumerate(r3):
        node(x, 1.1, t, fc=AMBER if i == 2 else TEAL)
        if i < len(r3) - 1: arrow(ax, x + 1.0, 1.1, r3[i + 1][0] - 1.0, 1.1)
    arrow(ax, 9.95, 1.1, 10.55, 1.1)
    ax.add_patch(Circle((10.75, 1.1), 0.2, fc="white", ec=INK, lw=1.5))
    ax.add_patch(Circle((10.75, 1.1), 0.12, fc=INK))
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
    box(3.35, 0.05, 5.3, 1.3, "Streamlit web application", "sliders: humidity, cloud, pressure, wind, recent rain ...\noutput: class, probabilities, advice")
    arrow(ax, 1.65, 1.85, 1.65, 0.7, head=False); arrow(ax, 1.65, 0.7, 3.35, 0.7)
    actor(ax, 10.4, 0.45, "")
    ax.text(10.75, 0.7, "User", fontsize=11, fontweight="bold", color=INK, va="center")
    arrow(ax, 10.05, 0.85, 8.65, 0.85); arrow(ax, 8.65, 0.45, 10.05, 0.45)
    save(fig, "architecture.png")


if __name__ == "__main__":
    use_case(); class_diagram(); sequence(); activity(); architecture()
    print("saved 4 UML diagrams to", OUT)

