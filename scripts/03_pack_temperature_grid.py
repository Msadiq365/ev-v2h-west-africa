"""Hourly parked-pack temperature for 10 cities x 2 thermal sets x 3 pavement coefficients x 2 vehicles (120 series).

Input:  data/weather_all_cities.csv (from 00_fetch_weather.py)
Output: data/pack_T_grid.npz (one 5-year hourly series per key 'City|schedule_SET_aCOEF')
Runtime: about 30 s.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import CITIES, DATA, PAVEMENT_COEFFS, THERMAL_SETS, pack_temperature

W = pd.read_csv(DATA / "weather_all_cities.csv", parse_dates=["time_lst"])
for c in ["T2M", "ALLSKY_SFC_SW_DWN"]:
    W[c] = pd.to_numeric(W[c], errors="coerce")
TB = {}
for city in CITIES:
    g = W[W.city == city].sort_values("time_lst")
    for sn, p in THERMAL_SETS.items():
        for a in PAVEMENT_COEFFS:
            for sch in ["commute", "home"]:
                TB[f"{city}|{sch}_{sn}_a{a}"] = pack_temperature(g.T2M.values, g.ALLSKY_SFC_SW_DWN.values,
                                                                 {**p, "a_under": a}, sch)
np.savez_compressed(DATA / "pack_T_grid.npz", **TB)
print(len(TB), "series written to data/pack_T_grid.npz")
