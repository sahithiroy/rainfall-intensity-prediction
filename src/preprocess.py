"""
Module 2 - Preprocessing, Module 3 - Feature engineering & target creation

Rainfall INTENSITY = rainfall rate in mm per hour. Classes follow the American
Meteorological Society (AMS) / WMO rain-rate categories:
    0  No Rain   : < 0.1 mm/h
    1  Light     : 0.1 - 2.5 mm/h
    2  Moderate  : 2.5 - 7.6 mm/h
    3  Heavy     : > 7.6 mm/h

Every input feature is known at (or before) the hour being predicted:
weather observed in that hour, its change over the last 1-3 hours, and rain
already observed in the previous 1-24 hours (persistence, as used in nowcasting).
The rain amount of the hour being predicted is never an input.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw_weather_hourly.csv"
CLEAN = ROOT / "data" / "clean_weather_hourly.csv"

CLASS_NAMES = ["No Rain", "Light", "Moderate", "Heavy"]
BINS = [-np.inf, 0.1, 2.5, 7.6, np.inf]          # mm/h, left-closed


def intensity_class(mm_per_h):
    return pd.cut(mm_per_h, bins=BINS, labels=[0, 1, 2, 3], right=False).astype(int)


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"])
    df = df.drop_duplicates(subset=["time"]).sort_values("time").reset_index(drop=True)

    # 1. Invalid values -> NaN, then time interpolation (weather changes smoothly hour to hour)
    df.loc[~df["relative_humidity_2m"].between(0, 100), "relative_humidity_2m"] = np.nan
    df.loc[df["precipitation"] < 0, "precipitation"] = np.nan
    num = df.select_dtypes("number").columns
    df[num] = df[num].interpolate(limit=3).fillna(df[num].median())

    # 2. Outliers: clip inputs to the 0.5th-99.5th percentile (never the target)
    feats = [c for c in num if c != "precipitation"]
    df[feats] = df[feats].clip(df[feats].quantile(0.005), df[feats].quantile(0.995), axis=1)

    # 3. Feature engineering
    df = add_features(df)
    df = df.dropna().reset_index(drop=True)

    # 4. Target
    df["intensity"] = intensity_class(df["precipitation"])
    return df


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Build the model's derived features from hourly weather sorted by time.
    Shared by training (preprocess) and the app's live mode, so both use identical features.
    Rows at the start lack enough history and come out with NaN in the tendency/rain columns."""
    df = df.copy()
    hr, mo = df["time"].dt.hour, df["time"].dt.month
    df["hour_sin"], df["hour_cos"] = np.sin(2 * np.pi * hr / 24), np.cos(2 * np.pi * hr / 24)
    df["month_sin"], df["month_cos"] = np.sin(2 * np.pi * mo / 12), np.cos(2 * np.pi * mo / 12)
    wd = np.deg2rad(df.pop("wind_direction_10m"))
    df["wind_dir_sin"], df["wind_dir_cos"] = np.sin(wd), np.cos(wd)
    df["dew_point_depression"] = df["temperature_2m"] - df["dew_point_2m"]
    for c in ["pressure_msl", "relative_humidity_2m", "cloud_cover", "cloud_cover_low", "temperature_2m"]:
        df[f"{c}_chg1h"] = df[c].diff(1)            # 1-hour tendency
        df[f"{c}_chg3h"] = df[c].diff(3)            # 3-hour tendency
    df["wind_gusts_chg1h"] = df["wind_gusts_10m"].diff(1)
    df["humidity_prev1h"] = df["relative_humidity_2m"].shift(1)
    df["cloud_cover_prev1h"] = df["cloud_cover"].shift(1)
    df["radiation_prev1h"] = df["shortwave_radiation"].shift(1)

    # Rain already observed BEFORE this hour (persistence)
    pr = df["precipitation"]
    df["rain_prev1h"] = pr.shift(1)
    df["rain_prev2h"] = pr.shift(2)
    df["rain_prev3h"] = pr.shift(3)
    df["rain_last6h"] = pr.shift(1).rolling(6).sum()
    df["rain_last24h"] = pr.shift(1).rolling(24).sum()
    return df


if __name__ == "__main__":
    raw = pd.read_csv(RAW)
    print("Raw:", raw.shape, "| missing values:", int(raw.isna().sum().sum()))
    clean = preprocess(raw)
    clean.to_csv(CLEAN, index=False)
    print("Clean:", clean.shape)
    print(clean["intensity"].value_counts().sort_index().rename(dict(enumerate(CLASS_NAMES))))
