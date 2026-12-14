"""
Modules 4-7: EDA, feature selection, model training (XGBoost + baselines), evaluation.

Run:  python src/train.py
Outputs: outputs/*.png, outputs/metrics.json, models/xgb_model.json, models/meta.json
"""
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import mutual_info_classif
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, precision_score, recall_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from preprocess import CLASS_NAMES, CLEAN, RAW, preprocess

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
OUT, MODELS = ROOT / "outputs", ROOT / "models"
OUT.mkdir(exist_ok=True); MODELS.mkdir(exist_ok=True)
SEED = 42
sns.set_theme(style="whitegrid")

# ------------------------------------------------------------------ load
df = pd.read_csv(CLEAN) if CLEAN.exists() else preprocess(pd.read_csv(RAW))
EXCLUDE = {"station", "time", "precipitation", "intensity"}
FEATURES = [c for c in df.columns if c not in EXCLUDE]
X, y = df[FEATURES], df["intensity"]
print(f"Dataset: {len(df)} hours, {len(FEATURES)} features")

# ------------------------------------------------------------------ EDA plots
counts = y.value_counts().sort_index()
plt.figure(figsize=(6, 4))
sns.barplot(x=[CLASS_NAMES[i] for i in counts.index], y=counts.values, palette="Blues_d")
plt.title("Rainfall intensity class distribution (hours)"); plt.ylabel("Hours"); plt.yscale("log")
plt.tight_layout(); plt.savefig(OUT / "01_class_distribution.png", dpi=150); plt.close()

corr = df[FEATURES + ["precipitation"]].corr()["precipitation"].drop("precipitation").sort_values()
plt.figure(figsize=(7, 9))
corr.plot.barh(color=np.where(corr > 0, "#2b7bba", "#d9534f"))
plt.title("Pearson correlation with rainfall rate (mm/h)")
plt.tight_layout(); plt.savefig(OUT / "02_correlation_with_rainfall.png", dpi=150); plt.close()

top_corr = corr.abs().sort_values(ascending=False).index[:12].tolist()
plt.figure(figsize=(10, 8))
sns.heatmap(df[top_corr + ["precipitation"]].corr(), cmap="RdBu_r", center=0, annot=True, fmt=".2f",
            annot_kws={"size": 7})
plt.title("Correlation heatmap (top features)")
plt.tight_layout(); plt.savefig(OUT / "03_correlation_heatmap.png", dpi=150); plt.close()

# ------------------------------------------------------------------ split
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
scaler = StandardScaler().fit(X_tr)
Xs_tr, Xs_te = scaler.transform(X_tr), scaler.transform(X_te)

# ------------------------------------------------------------------ feature selection
mi = pd.Series(mutual_info_classif(X_tr, y_tr, random_state=SEED), index=FEATURES)
rf_sel = RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=SEED).fit(X_tr, y_tr)
rf_imp = pd.Series(rf_sel.feature_importances_, index=FEATURES)
xgb_sel = XGBClassifier(n_estimators=300, max_depth=6, learning_rate=0.1, tree_method="hist",
                        random_state=SEED, n_jobs=-1).fit(X_tr, y_tr)
xgb_imp = pd.Series(xgb_sel.feature_importances_, index=FEATURES)
rank = pd.DataFrame({"corr": corr.abs().reindex(FEATURES), "mutual_info": mi,
                     "rf": rf_imp, "xgb": xgb_imp})
rank["avg_rank"] = rank.rank(ascending=False).mean(axis=1)
rank = rank.sort_values("avg_rank")
rank.to_csv(OUT / "feature_ranking.csv")
N_SELECTED = 20
SELECTED = rank.index[:N_SELECTED].tolist()
print("Selected features:", SELECTED)

plt.figure(figsize=(7, 8))
xgb_imp.sort_values().plot.barh(color="#2b7bba")
plt.title("XGBoost feature importance (gain)")
plt.tight_layout(); plt.savefig(OUT / "04_xgb_feature_importance.png", dpi=150); plt.close()

# ------------------------------------------------------------------ models
def evaluate(name, model, Xa, Xb, feature_set):
    if name == "SVM":
        idx = np.random.RandomState(SEED).choice(len(Xa), 15000, replace=False)
        model.fit(Xa[idx], y_tr.values[idx])
    else:
        model.fit(Xa, y_tr)
    p = model.predict(Xb)
    m = {"model": name, "features": feature_set,
         "accuracy": accuracy_score(y_te, p),
         "precision_w": precision_score(y_te, p, average="weighted", zero_division=0),
         "recall_w": recall_score(y_te, p, average="weighted", zero_division=0),
         "f1_w": f1_score(y_te, p, average="weighted"),
         "f1_macro": f1_score(y_te, p, average="macro")}
    print(f"{name:14s} [{feature_set:8s}] acc={m['accuracy']:.4f}  f1_w={m['f1_w']:.4f}  f1_macro={m['f1_macro']:.4f}")
    return m, p

XGB_PARAMS = dict(n_estimators=800, max_depth=7, learning_rate=0.05, subsample=0.9,
                  colsample_bytree=0.8, min_child_weight=1, gamma=0.0, reg_lambda=1.0,
                  tree_method="hist", objective="multi:softprob", eval_metric="mlogloss",
                  random_state=SEED, n_jobs=-1)

def models():
    return {
        "Decision Tree": DecisionTreeClassifier(max_depth=12, random_state=SEED),
        "SVM": SVC(kernel="rbf", C=10, gamma="scale", random_state=SEED),  # trained on a 15k sample (O(n^2) cost)
        "Random Forest": RandomForestClassifier(n_estimators=400, n_jobs=-1, random_state=SEED),
        "XGBoost": XGBClassifier(**XGB_PARAMS),
    }

sel_idx = [FEATURES.index(f) for f in SELECTED]
results, preds = [], {}
for fs, (A, B, As, Bs) in {
    "All": (X_tr, X_te, Xs_tr, Xs_te),
    "Selected": (X_tr[SELECTED], X_te[SELECTED], Xs_tr[:, sel_idx], Xs_te[:, sel_idx]),
}.items():
    for name, mdl in models().items():
        a, b = (As, Bs) if name == "SVM" else (A, B)   # SVM needs scaled inputs
        m, p = evaluate(name, mdl, a, b, fs)
        results.append(m); preds[(name, fs)] = (p, mdl)

baseline = float((y_te == 0).mean())
print(f"Majority-class baseline (always No Rain): {baseline:.4f}")
res = pd.DataFrame(results)
res.to_csv(OUT / "model_comparison.csv", index=False)

# best feature set for XGBoost
best_fs = res[res.model == "XGBoost"].sort_values("accuracy", ascending=False).iloc[0]["features"]
final_feats = FEATURES if best_fs == "All" else SELECTED
p_best, xgb_final = preds[("XGBoost", best_fs)]

# 5-fold cross-validation of final XGBoost (on training data) for robustness
cv = cross_val_score(XGBClassifier(**XGB_PARAMS), X_tr[final_feats], y_tr,
                     cv=StratifiedKFold(5, shuffle=True, random_state=SEED), scoring="accuracy", n_jobs=1)
print(f"XGBoost 5-fold CV accuracy: {cv.mean():.4f} +/- {cv.std():.4f}")

# ------------------------------------------------------------------ result plots
plt.figure(figsize=(9, 4.5))
sns.barplot(data=res, x="model", y="accuracy", hue="features", palette=["#9ecae1", "#2171b5"])
plt.ylim(res.accuracy.min() - 0.05, 1.0); plt.title("Model accuracy: all vs selected features")
for c in plt.gca().containers: plt.bar_label(c, fmt="%.3f", fontsize=8)
plt.tight_layout(); plt.savefig(OUT / "05_model_comparison.png", dpi=150); plt.close()

cm = confusion_matrix(y_te, p_best)
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=CLASS_NAMES, yticklabels=CLASS_NAMES)
plt.xlabel("Predicted"); plt.ylabel("Actual"); plt.title(f"XGBoost confusion matrix ({best_fs} features)")
plt.tight_layout(); plt.savefig(OUT / "06_xgb_confusion_matrix.png", dpi=150); plt.close()

report = classification_report(y_te, p_best, target_names=CLASS_NAMES, digits=4, output_dict=True)
print(classification_report(y_te, p_best, target_names=CLASS_NAMES, digits=4))

try:
    import shap
    sample = X_te[final_feats].sample(min(1500, len(X_te)), random_state=SEED)
    sv = shap.TreeExplainer(xgb_final).shap_values(sample)
    sv_heavy = sv[:, :, 3] if np.ndim(sv) == 3 else sv[3]
    shap.summary_plot(sv_heavy, sample, show=False, max_display=15)
    plt.title("SHAP: what drives a HEAVY rain prediction"); plt.tight_layout()
    plt.savefig(OUT / "07_shap_heavy_rain.png", dpi=150); plt.close()
except Exception as e:
    print("SHAP skipped:", e)

# ------------------------------------------------------------------ save
xgb_final.save_model(MODELS / "xgb_model.json")
meta = {"features": final_feats, "feature_set": best_fs, "class_names": CLASS_NAMES,
        "feature_medians": X_tr[final_feats].median().to_dict(),
        "test_accuracy": float(accuracy_score(y_te, p_best)),
        "cv_accuracy_mean": float(cv.mean()), "cv_accuracy_std": float(cv.std()),
        "n_hours": int(len(df)), "stations": sorted(df.station.unique().tolist()),
        "baseline_accuracy": baseline, "f1_macro": float(f1_score(y_te, p_best, average="macro")),
        "f1_weighted": float(f1_score(y_te, p_best, average="weighted")),
        "date_range": [str(df.time.min())[:10], str(df.time.max())[:10]]}
json.dump(meta, open(MODELS / "meta.json", "w"), indent=2)
json.dump({"comparison": results, "xgb_report": report, "cv": cv.tolist()},
          open(OUT / "metrics.json", "w"), indent=2)
print(f"\nFINAL XGBoost test accuracy: {meta['test_accuracy']*100:.2f}%  (features: {best_fs})")

