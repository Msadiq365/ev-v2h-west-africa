"""
Download hourly weather from NASA POWER for the V2G hot-climate study.

Variables (hourly, local solar time):
  T2M                air temperature at 2 m (degC)
  ALLSKY_SFC_SW_DWN  global horizontal irradiance (W/m2)
  WS2M               wind speed at 2 m (m/s)

Run:   python scripts/00_fetch_weather.py
Output: one CSV per city in data/weather/, plus data/weather_all_cities.csv (combined).
Needs only Python's standard library and pandas. No API key.
"""
import json
import os
import time
import urllib.request

import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"

YEARS = [2019, 2020, 2021, 2022, 2023]   # five years: one typical year can mislead
PARAMS = "T2M,ALLSKY_SFC_SW_DWN,WS2M"

CITIES = {
    # Nigeria (Wu et al. 2026 covered the first four)
    "Kano":          (11.99, 8.54),
    "Kaduna":        (10.48, 7.47),
    "Lagos":         (6.57, 3.33),
    "Ibadan":        (7.41, 3.91),
    "Abuja":         (9.06, 7.49),
    "Port_Harcourt": (4.82, 7.03),
    "Katsina":       (12.99, 7.60),   # nearest large town to Babura
    # Rest of Africa
    "Accra":         (5.65, -0.16),
    "Nairobi":       (-1.25, 36.79),
    "Cairo":         (29.74, 31.20),
    "Johannesburg":  (-26.19, 28.02),
    "Khartoum":      (15.60, 32.55),
    # References from the V2G literature
    "Madrid":        (40.42, -3.70),
    "Amsterdam":     (52.37, 4.90),
    "Phoenix":       (33.45, -112.07),
}

URL = ("https://power.larc.nasa.gov/api/temporal/hourly/point"
       "?parameters={p}&community=RE&longitude={lon}&latitude={lat}"
       "&start={y}0101&end={y}1231&format=JSON&time-standard=LST")

os.makedirs(DATA / "weather", exist_ok=True)
frames = []
for city, (lat, lon) in CITIES.items():
    out = DATA / "weather" / f"{city}.csv"
    if os.path.exists(out):
        print(f"{city}: already downloaded")
        frames.append(pd.read_csv(out))
        continue
    parts = []
    for y in YEARS:
        for attempt in range(3):
            try:
                with urllib.request.urlopen(URL.format(p=PARAMS, lat=lat, lon=lon, y=y), timeout=120) as r:
                    j = json.load(r)
                break
            except Exception as e:
                print(f"  {city} {y}: attempt {attempt + 1} failed ({e}); retrying")
                time.sleep(10)
        else:
            raise SystemExit(f"Could not download {city} {y}")
        p = j["properties"]["parameter"]
        df = pd.DataFrame({k: pd.Series(v) for k, v in p.items()})
        df.index = pd.to_datetime(df.index, format="%Y%m%d%H")
        parts.append(df)
        time.sleep(1)   # be polite to the API
    df = pd.concat(parts).rename_axis("time_lst").reset_index()
    df = df.replace(-999, pd.NA)   # NASA POWER fill value
    df.insert(0, "city", city); df.insert(1, "lat", lat); df.insert(2, "lon", lon)
    df.to_csv(out, index=False)
    frames.append(df)
    print(f"{city}: {len(df)} hours, mean T2M {pd.to_numeric(df['T2M']).mean():.1f} C, "
          f"missing {df.isna().sum().sum()} values")

pd.concat(frames).to_csv(DATA / "weather_all_cities.csv", index=False)
print("Done: weather_all_cities.csv")
