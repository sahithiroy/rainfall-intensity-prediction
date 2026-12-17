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


def _fake_live_raw(n=96):
    """Real raw rows, re-timed so they run from 2 days ago to 2 days ahead (no internet needed)."""
    raw = pd.read_csv(RAW).iloc[-n:].drop(columns=["station"]).reset_index(drop=True)
    import live
    start = live.current_hour() - pd.Timedelta(hours=48)
    raw["time"] = pd.date_range(start, periods=n, freq="h").strftime("%Y-%m-%dT%H:%M")
    return raw


# TC12
def test_live_features_match_training_features():
    import live
    raw = pd.read_csv(RAW).iloc[-500:].reset_index(drop=True)
    lv = live.build_features(raw.drop(columns=["station"])).set_index("time")
    tr = preprocess(raw).set_index("time")
    common = tr.index.intersection(lv.index)
    assert len(common) > 400
    # time, wind-direction and rain-history features are never clipped, so they must match exactly
    cols = ["hour_sin", "hour_cos", "month_sin", "month_cos", "rain_prev1h", "rain_prev3h",
            "rain_last6h", "rain_last24h"]
    pd.testing.assert_frame_equal(lv.loc[common, cols], tr.loc[common, cols])
    assert not lv.loc[common, META["features"]].isna().any().any()


# TC13
def test_streamlit_app_live_mode_with_fake_api(monkeypatch):
    import live
    from streamlit.testing.v1 import AppTest
    fake = _fake_live_raw()
    monkeypatch.setattr(live, "fetch_hourly", lambda *a, **k: fake.copy())
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    at.sidebar.radio[0].set_value("Live (Open-Meteo)").run()
    assert not at.exception
    assert not at.error
    assert len(at.metric) == 1
    assert len(at.dataframe) >= 1          # next-hours table
