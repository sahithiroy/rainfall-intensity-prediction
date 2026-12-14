"""
Module 8 - Prediction web app (Streamlit)
Run:  streamlit run app.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent
meta = json.load(open(ROOT / "models" / "meta.json"))
model = XGBClassifier(); model.load_model(ROOT / "models" / "xgb_model.json")
FEATS, MED, CLASSES = meta["features"], meta["feature_medians"], meta["class_names"]
ICON = {"No Rain": "☀️", "Light": "🌦️", "Moderate": "🌧️", "Heavy": "⛈️"}
ADVICE = {
    "No Rain": "Dry hour (< 0.1 mm/h). Field work, spraying and irrigation can go ahead.",
    "Light": "Light rain (0.1–2.5 mm/h). Postpone pesticide spraying; outdoor work mostly fine.",
    "Moderate": "Moderate rain (2.5–7.6 mm/h). Skip irrigation; expect slow traffic and puddling.",
    "Heavy": "Heavy rain (> 7.6 mm/h). Risk of waterlogging and flash floods. Secure harvest, clear drains.",
}

st.set_page_config(page_title="Rainfall Intensity Prediction", page_icon="🌧️", layout="wide")
st.title("🌧️ Rainfall Intensity Prediction using XGBoost")
st.caption(f"Trained on {meta['n_hours']:,} hours of Tirupati weather ({meta['date_range'][0]} → "
           f"{meta['date_range'][1]}) · test accuracy **{meta['test_accuracy']*100:.2f}%** · "
           f"5-fold CV {meta['cv_accuracy_mean']*100:.2f}%")

# Main inputs as sliders; the remaining (tendency) features default to "no change"/median.
SLIDERS = {
    "relative_humidity_2m": ("Relative humidity (%)", 20.0, 100.0),
    "temperature_2m": ("Temperature (°C)", 15.0, 42.0),
    "dew_point_2m": ("Dew point (°C)", 5.0, 28.0),
    "pressure_msl": ("Sea-level pressure (hPa)", 995.0, 1020.0),
    "cloud_cover": ("Total cloud cover (%)", 0.0, 100.0),
    "cloud_cover_low": ("Low cloud cover (%)", 0.0, 100.0),
    "cloud_cover_mid": ("Mid cloud cover (%)", 0.0, 100.0),
    "cloud_cover_high": ("High cloud cover (%)", 0.0, 100.0),
    "wind_speed_10m": ("Wind speed (km/h)", 0.0, 40.0),
    "wind_gusts_10m": ("Wind gusts (km/h)", 0.0, 70.0),
    "shortwave_radiation": ("Solar radiation (W/m²)", 0.0, 1000.0),
    "rain_prev1h": ("Rain in the previous hour (mm)", 0.0, 20.0),
    "rain_last6h": ("Rain in the last 6 hours (mm)", 0.0, 60.0),
    "rain_last24h": ("Rain in the last 24 hours (mm)", 0.0, 120.0),
}
sb = st.sidebar
month = sb.selectbox("Month", list(range(1, 13)), index=10,
                     format_func=lambda m: pd.Timestamp(2024, m, 1).strftime("%B"))
hour = sb.slider("Hour of day", 0, 23, 15)
sb.markdown("### Weather this hour")
vals = dict(MED)
for k, (label, lo, hi) in SLIDERS.items():
    vals[k] = sb.slider(label, lo, hi, float(np.clip(MED.get(k, lo), lo, hi)))

# Optional tendency inputs: how the weather has changed recently. 0 = "no change".
# Heavy rain usually comes with humidity rising and temperature falling over 1-3 hours.
TENDENCY_SLIDERS = {
    "pressure_msl_chg1h": ("Pressure change, last 1 h (hPa)", -3.0, 3.0, 0.1),
    "pressure_msl_chg3h": ("Pressure change, last 3 h (hPa)", -6.0, 6.0, 0.1),
    "relative_humidity_2m_chg1h": ("Humidity change, last 1 h (%)", -20.0, 20.0, 1.0),
    "relative_humidity_2m_chg3h": ("Humidity change, last 3 h (%)", -40.0, 40.0, 1.0),
    "temperature_2m_chg1h": ("Temperature change, last 1 h (°C)", -5.0, 5.0, 0.1),
    "temperature_2m_chg3h": ("Temperature change, last 3 h (°C)", -8.0, 8.0, 0.1),
}
tend = {}
with sb.expander("Recent changes (optional)"):
    st.caption("Negative = drop, positive = rise. Leave at 0 for 'no change'.")
    for k, (label, lo, hi, step) in TENDENCY_SLIDERS.items():
        tend[k] = st.slider(label, lo, hi, 0.0, step)

# derived features (tendencies not covered by the sliders are set to "no change")
vals["hour_sin"], vals["hour_cos"] = np.sin(2*np.pi*hour/24), np.cos(2*np.pi*hour/24)
vals["month_sin"], vals["month_cos"] = np.sin(2*np.pi*month/12), np.cos(2*np.pi*month/12)
vals["dew_point_2m"] = min(vals["dew_point_2m"], vals["temperature_2m"])
vals["dew_point_depression"] = vals["temperature_2m"] - vals["dew_point_2m"]
vals["vapour_pressure_deficit"] = 0.6108*np.exp(17.27*vals["temperature_2m"]/(vals["temperature_2m"]+237.3)) \
                                  * (1 - vals["relative_humidity_2m"]/100)
for k in [f for f in FEATS if f.endswith(("_chg1h", "_chg3h"))]:
    vals[k] = 0.0
vals.update(tend)
vals["humidity_prev1h"] = float(np.clip(vals["relative_humidity_2m"] - tend["relative_humidity_2m_chg1h"], 0, 100))
vals["cloud_cover_prev1h"] = vals["cloud_cover"]
vals["radiation_prev1h"] = vals["shortwave_radiation"]
vals["rain_prev2h"] = vals["rain_prev3h"] = min(vals["rain_prev1h"], vals["rain_last6h"])

x = pd.DataFrame([{f: vals[f] for f in FEATS}])
proba = model.predict_proba(x)[0]
cls = CLASSES[int(proba.argmax())]

c1, c2 = st.columns([1, 1.4])
with c1:
    st.markdown(f"## {ICON[cls]} {cls}")
    st.metric("Confidence", f"{proba.max()*100:.1f}%")
    st.info(ADVICE[cls])
with c2:
    st.markdown("#### Probability of each intensity class")
    st.bar_chart(pd.DataFrame({"Probability": proba}, index=CLASSES))

with st.expander("Model evaluation figures"):
    for img in sorted((ROOT / "outputs").glob("*.png")):
        st.image(str(img), caption=img.stem.replace("_", " "))
