"""
Live mode - current weather from the free Open-Meteo Forecast API (no key, no cost).

Downloads the same hourly variables the model was trained on (see fetch_data.HOURLY) for the
last 2 days and the next 2 days, builds the features with the same code used in training
(preprocess.add_features), and returns one feature row per hour.

Hours up to now use Open-Meteo's best estimate of what happened; later hours use its forecast.
"""
import json
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

from fetch_data import HOURLY, LAT, LON
from preprocess import add_features

API = "https://api.open-meteo.com/v1/forecast"
TZ = "Asia/Kolkata"


def fetch_hourly(lat: float = LAT, lon: float = LON, past_days: int = 2, forecast_days: int = 2,
                 timeout: int = 20) -> pd.DataFrame:
    """Hourly weather around now. Needs internet; raises on network or API errors."""
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "hourly": ",".join(HOURLY),
                                "past_days": past_days, "forecast_days": forecast_days,
                                "timezone": TZ})
    with urllib.request.urlopen(f"{API}?{q}", timeout=timeout) as r:
        js = json.loads(r.read())
    if "hourly" not in js:
        raise RuntimeError(js.get("reason", "Open-Meteo returned no hourly data"))
    return pd.DataFrame(js["hourly"])


def build_features(raw: pd.DataFrame) -> pd.DataFrame:
    """Clean lightly (as in training) and add the model's features. Keeps the time column."""
    df = raw.copy()
    df["time"] = pd.to_datetime(df["time"])
    df = df.drop_duplicates(subset=["time"]).sort_values("time").reset_index(drop=True)
    df.loc[~df["relative_humidity_2m"].between(0, 100), "relative_humidity_2m"] = np.nan
    df.loc[df["precipitation"] < 0, "precipitation"] = np.nan
    num = df.select_dtypes("number").columns
    df[num] = df[num].interpolate(limit=3, limit_direction="both")
    return add_features(df)


def current_hour(now: pd.Timestamp | None = None) -> pd.Timestamp:
    now = now if now is not None else pd.Timestamp.now(tz=TZ).tz_localize(None)
    return now.floor("h")
