"""Fade changes per run, and the city summaries quoted in Section 3, for 12 and 10 models.

Input:  results/robustness_grid_ageing_runs.csv
Outputs: results/robustness_grid_deltas.csv (Supplementary Data S1), robustness_grid_city_summary.csv,
         robustness_grid_summary_with_exclusion.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import EXCLUDED_IN_10_MODEL_SET, RESULTS

r = pd.read_csv(RESULTS / "robustness_grid_ageing_runs.csv")
r[["schedule", "thermal", "a"]] = r["case"].str.extract(r"(commute|home)_(NREL|KUL)_a([\d.]+)")
r["a"] = r["a"].astype(float)
w = r.pivot_table(index=["schedule", "thermal", "a", "city", "model"], columns="scenario", values="fade10y_pct").reset_index()
w["d_V2H"] = np.where(w.schedule == "home", w["V2H_day55"] - w["baseline_immediate"], w["V2H_floor55"] - w["baseline_immediate"])
w["d_late"] = w["late_charge"] - w["baseline_immediate"]
w.to_csv(RESULTS / "robustness_grid_deltas.csv", index=False)


def summ(df, label):
    g = df.groupby(["schedule", "thermal", "a", "city"]).agg(
        n=("model", "size"), V2H_helps=("d_V2H", lambda s: int((s < 0).sum())), V2H_med=("d_V2H", "median"),
        late_helps=("d_late", lambda s: int((s < 0).sum())), late_med=("d_late", "median")).reset_index()
    g["set"] = label
    return g


summ(w, "all 12").to_csv(RESULTS / "robustness_grid_city_summary.csv", index=False)
G = pd.concat([summ(w, "all 12"), summ(w[~w.model.isin(EXCLUDED_IN_10_MODEL_SET)], "10 models")])
G.to_csv(RESULTS / "robustness_grid_summary_with_exclusion.csv", index=False)
for sch, col in [("commute", "late_med"), ("commute", "V2H_med"), ("home", "V2H_med")]:
    t = G[G.schedule == sch].groupby(["set", "city"])[col].agg(["mean", "min", "max"]).round(2)
    print(f"\n{sch} {col} (pp; mean, min, max over settings)\n", t.to_string())
