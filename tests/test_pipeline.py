"""Automated tests for the rainfall-intensity pipeline.  Run:  python -m pytest -v tests"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from preprocess import CLASS_NAMES, RAW, intensity_class, preprocess  # noqa: E402

META = json.load(open(ROOT / "models" / "meta.json"))


@pytest.fixture(scope="module")
def clean():
    return preprocess(pd.read_csv(RAW))


@pytest.fixture(scope="module")
def model():
    from xgboost import XGBClassifier
    m = XGBClassifier(); m.load_model(ROOT / "models" / "xgb_model.json")
    return m


# TC01
def test_intensity_class_boundaries():
    mm = pd.Series([0.0, 0.09, 0.1, 2.49, 2.5, 7.59, 7.6, 50.0])
    assert intensity_class(mm).tolist() == [0, 0, 1, 1, 2, 2, 3, 3]


# TC02
def test_raw_data_complete():
    raw = pd.read_csv(RAW)
    assert len(raw) == 70128                      # 8 years x 8766 hours
    assert raw["time"].is_unique


# TC03
def test_preprocess_no_missing_values(clean):
    assert clean.isna().sum().sum() == 0


# TC04
def test_humidity_in_valid_range(clean):
    assert clean["relative_humidity_2m"].between(0, 100).all()


# TC05
def test_no_target_leakage(clean):
    feats = META["features"]
    assert "precipitation" not in feats and "intensity" not in feats
    # rain history must come strictly from earlier hours
    assert np.allclose(clean["rain_prev1h"].iloc[1:].values, clean["precipitation"].iloc[:-1].values)


# TC06
def test_all_four_classes_present(clean):
    assert sorted(clean["intensity"].unique()) == [0, 1, 2, 3]
    assert CLASS_NAMES == ["No Rain", "Light", "Moderate", "Heavy"]


# TC07
def test_model_outputs_valid_probabilities(model, clean):
    p = model.predict_proba(clean[META["features"]].head(100))
    assert p.shape == (100, 4)
    assert np.allclose(p.sum(axis=1), 1.0, atol=1e-5)


# TC08
def test_reported_accuracy_is_reproducible(model, clean):
    from sklearn.model_selection import train_test_split
    X, y = clean[META["features"]], clean["intensity"]
    _, X_te, _, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    acc = (model.predict(X_te) == y_te.values).mean()
    assert abs(acc - META["test_accuracy"]) < 1e-9
    assert acc > META["baseline_accuracy"]


# TC09
def test_typical_dry_conditions_predict_no_rain(model):
    x = pd.DataFrame([{f: META["feature_medians"][f] for f in META["features"]}])
    assert int(model.predict(x)[0]) == 0


# TC10
def test_stormy_conditions_predict_rain(model):
    v = dict(META["feature_medians"])
    v.update(relative_humidity_2m=97, cloud_cover=100, cloud_cover_low=100, cloud_cover_mid=100,
             rain_prev1h=8, rain_last6h=40, rain_last24h=80, shortwave_radiation=20)
    x = pd.DataFrame([{f: v[f] for f in META["features"]}])
    assert int(model.predict(x)[0]) >= 2


# TC11
def test_streamlit_app_runs_without_errors():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not at.exception
    assert len(at.metric) == 1
