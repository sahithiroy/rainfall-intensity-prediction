"""Column-width (3.4 in) figures for the research paper -> docs/paper_build/fig_*.png
Run: python docs/paper_build/make_figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from sklearn.metrics import confusion_matrix  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from xgboost import XGBClassifier  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7})
INK, TEAL, ORANGE, GREY = "#1b2a3a", "#1f7a8c", "#e8963a", "#9aa5b1"
W = 3.4

meta = json.loads((ROOT / "models" / "meta.json").read_text())
metrics = json.loads((ROOT / "outputs" / "metrics.json").read_text())
extra = json.loads((ROOT / "outputs" / "paper_extra.json").read_text())


def save(fig, name):
    fig.savefig(HERE / name, dpi=300, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------- Fig 1: pipeline
steps = [("ERA5 hourly data (Open-Meteo API)", "Tirupati, 2018-2025, 14 variables, 70,128 h"),
         ("Pre-processing", "de-duplication, interpolation, percentile clipping"),
         ("Feature engineering", "cyclic time, tendencies, lagged rainfall (38 features)"),
         ("Target labelling", "rain rate (mm/h) -> No Rain / Light / Moderate / Heavy"),
         ("Feature ranking", "|r|, mutual information, RF and XGBoost importance"),
         ("Model training and evaluation", "XGBoost, RF, SVM, DT; 80/20 split, 5-fold CV"),
         ("Explanation and deployment", "TreeSHAP; Streamlit web application")]
fig, ax = plt.subplots(figsize=(W, 3.9))
ax.set_xlim(0, 1); ax.set_ylim(0, len(steps)); ax.axis("off")
bh = 0.72
for i, (t, s) in enumerate(steps):
    y = len(steps) - i - 1 + (1 - bh) / 2
    col = ORANGE if i == 5 else (INK if i in (0, 6) else TEAL)
    ax.add_patch(FancyBboxPatch((0.04, y), 0.92, bh, boxstyle="round,pad=0,rounding_size=0.06",
                                fc=col, ec="none", mutation_aspect=1))
    tc = INK if i == 5 else "white"
    ax.text(0.5, y + bh * 0.66, t, ha="center", va="center", color=tc, fontsize=7.6, fontweight="bold")
    ax.text(0.5, y + bh * 0.27, s, ha="center", va="center", color=tc, fontsize=6.6)
    if i < len(steps) - 1:
        ax.annotate("", xy=(0.5, y - (1 - bh) + 0.02), xytext=(0.5, y - 0.01),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, mutation_scale=7))
save(fig, "fig_pipeline.png")

# ---------------------------------------------------------------- Fig 2: model comparison
res = pd.DataFrame(metrics["comparison"])
order = ["Decision Tree", "SVM", "Random Forest", "XGBoost"]
fig, ax = plt.subplots(figsize=(W, 2.3))
x = np.arange(len(order)); bw = 0.36
for k, (fs, col) in enumerate([("All", TEAL), ("Selected", GREY)]):
    v = [res[(res.model == m) & (res.features == fs)].accuracy.iloc[0] * 100 for m in order]
    bars = ax.bar(x + (k - 0.5) * bw, v, bw, color=col, label=f"{fs} features" if fs == "All" else "Top-20 features")
    ax.bar_label(bars, fmt="%.1f", fontsize=6, padding=1)
base, pers = meta["baseline_accuracy"] * 100, extra["random_split_persistence"]["accuracy"] * 100
ax.axhline(pers, color=ORANGE, lw=0.8, ls="--", label=f"Persistence baseline ({pers:.1f})")
ax.axhline(base, color=INK, lw=0.7, ls=":", label=f"Majority baseline ({base:.1f})")
ax.set_xticks(x, ["DT", "SVM", "RF", "XGBoost"]); ax.set_ylim(80, 97.5); ax.set_ylabel("Test accuracy (%)")
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(loc="upper left", frameon=False, ncol=2, columnspacing=1.0, handlelength=1.6)
save(fig, "fig_models.png")

# ---------------------------------------------------------------- Fig 3: confusion matrix
df = pd.read_csv(ROOT / "data" / "clean_weather_hourly.csv")
X, y = df[meta["features"]], df["intensity"]
_, X_te, _, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
model = XGBClassifier(); model.load_model(ROOT / "models" / "xgb_model.json")
cm = confusion_matrix(y_te, model.predict(X_te))
cmn = cm / cm.sum(1, keepdims=True)
fig, ax = plt.subplots(figsize=(W * 0.82, 2.5))
ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1)
names = meta["class_names"]
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{cm[i, j]}\n({cmn[i, j]:.2f})", ha="center", va="center", fontsize=6.5,
                color="white" if cmn[i, j] > 0.55 else INK)
ax.set_xticks(range(4), names); ax.set_yticks(range(4), names)
ax.set_xlabel("Predicted class"); ax.set_ylabel("Actual class")
save(fig, "fig_cm.png")
print("confusion matrix\n", cm)

# ---------------------------------------------------------------- Fig 4: SHAP (Heavy)
import shap  # noqa: E402
sample = X_te.sample(1500, random_state=42)
sv = shap.TreeExplainer(model).shap_values(sample)
svh = sv[:, :, 3] if np.ndim(sv) == 3 else sv[3]
imp = pd.Series(np.abs(svh).mean(0), index=sample.columns).sort_values(ascending=False)
direction = {c: np.corrcoef(sample[c], svh[:, k])[0, 1] for k, c in enumerate(sample.columns)}
print("Top-10 mean |SHAP| for Heavy (direction = corr(feature, SHAP)):")
for c in imp.index[:10]: print(f"  {c:28s} {imp[c]:.3f}  dir={direction[c]:+.2f}")
shap.summary_plot(svh, sample, show=False, max_display=10, plot_size=(W, 2.9), color_bar_label="Feature value")
f = plt.gcf()
for a in f.axes:
    a.tick_params(labelsize=6.5); a.xaxis.label.set_size(7); a.yaxis.label.set_size(7)
f.axes[0].set_xlabel("SHAP value (Heavy class)")
save(f, "fig_shap.png")
