"""
Module 1 - Data Collection
Downloads 8 years (2018-2025) of HOURLY meteorological data for Tirupati
(ECMWF ERA5 reanalysis served by the free Open-Meteo Historical Weather API - no key needed).

Output: data/raw_weather_hourly.csv
"""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw_weather_hourly.csv"

STATION, LAT, LON = "Tirupati", 13.63, 79.42
START, END = "2018-01-01", "2025-12-31"
HOURLY = [
    "temperature_2m", "relative_humidity_2m", "dew_point_2m", "pressure_msl",
    "cloud_cover", "cloud_cover_low", "cloud_cover_mid", "cloud_cover_high",
    "wind_speed_10m", "wind_direction_10m", "wind_gusts_10m",
    "shortwave_radiation", "vapour_pressure_deficit",
    "precipitation",                      # mm in the hour -> TARGET source
]
API = "https://archive-api.open-meteo.com/v1/archive"


def main():
    q = urllib.parse.urlencode({"latitude": LAT, "longitude": LON, "start_date": START,
                                "end_date": END, "hourly": ",".join(HOURLY),
                                "timezone": "Asia/Kolkata"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(f"{API}?{q}", timeout=300) as r:
                js = json.loads(r.read()); break
        except Exception as e:            # HTTP 429 = rate limit -> wait and retry
            print(f"retry in {90 * (attempt + 1)}s: {e}", flush=True)
            time.sleep(90 * (attempt + 1))
    else:
        raise RuntimeError("download failed")
    df = pd.DataFrame(js["hourly"])
    df.insert(0, "station", STATION)
    OUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} hourly rows x {df.shape[1]} cols -> {OUT}")


if __name__ == "__main__":
    main()
