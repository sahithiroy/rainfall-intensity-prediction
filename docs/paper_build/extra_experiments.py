"""Extra experiments for the research paper (run once; results -> outputs/paper_extra.json).

1. Persistence baseline: predict the intensity class of the previous hour.
2. Chronological hold-out: train XGBoost on 2018-2023, test on 2024-2025
   (guards against optimism from the random split of autocorrelated hourly data).
Run: python docs/paper_build/extra_experiments.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, recall_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from preprocess import intensity_class  # noqa: E402

meta = json.loads((ROOT / "models" / "meta.json").read_text())
FEATS = meta["features"]
df = pd.read_csv(ROOT / "data" / "clean_weather_hourly.csv", parse_dates=["time"])
X, y = df[FEATS], df["intensity"]
persist_all = intensity_class(df["rain_prev1h"])


def scores(y_true, p):
    return {"accuracy": accuracy_score(y_true, p),
            "f1_w": f1_score(y_true, p, average="weighted"),
            "f1_macro": f1_score(y_true, p, average="macro"),
            "recall_per_class": recall_score(y_true, p, average=None, labels=[0, 1, 2, 3],
                                             zero_division=0).tolist()}


out = {}
# --- same random split as train.py
_, X_te, _, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
out["random_split_persistence"] = scores(y_te, persist_all.loc[y_te.index])

# --- chronological hold-out
tr, te = df["time"] < "2024-01-01", df["time"] >= "2024-01-01"
params = dict(n_estimators=800, max_depth=7, learning_rate=0.05, subsample=0.9, colsample_bytree=0.8,
              tree_method="hist", objective="multi:softprob", eval_metric="mlogloss",
              random_state=42, n_jobs=-1)
m = XGBClassifier(**params).fit(X[tr], y[tr])
out["chrono"] = {"train_hours": int(tr.sum()), "test_hours": int(te.sum()),
                 "xgboost": scores(y[te], m.predict(X[te])),
                 "persistence": scores(y[te], persist_all[te]),
                 "majority": float((y[te] == 0).mean())}

(ROOT / "outputs" / "paper_extra.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
