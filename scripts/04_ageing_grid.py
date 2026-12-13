"""Ten-year ageing for every pack-temperature series, ageing model and charging profile (3,600 runs).

Input:  data/pack_T_grid.npz (from 03_pack_temperature_grid.py)
Output: results/robustness_grid_ageing_runs.csv
Runtime: about 25 min on two cores. Use --quick to run one city as a check.
"""
import argparse, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import DATA, MODELS, PROFILES, RESULTS, hourly_soc, load_blast

NPZ = DATA / "pack_T_grid.npz"


def job(args):
    key, model = args
    models = load_blast()
    city, case = key.split("|")
    Tb = np.load(NPZ)[key]
    Tb = np.concatenate([Tb, Tb])                 # 2019-2023 repeated to cover 10 years
    n = len(Tb); t = np.arange(n) * 3600.0
    out = []
    for sc, knots in PROFILES[case.split("_")[0]].items():
        c = getattr(models, model)()
        c.simulate_battery_life({"Time_s": t, "SOC": hourly_soc(knots, n), "Temperature_C": Tb})
        out.append(dict(city=city, case=case, model=model, scenario=sc, fade10y_pct=100 * (1 - float(c.outputs["q"][-1]))))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--quick", action="store_true"); ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    keys = list(np.load(NPZ).keys())
    if args.quick:
        keys = [k for k in keys if k.startswith("Kano|") and k.endswith("_a0.0")]
    tasks = [(k, m) for k in keys for m in MODELS]
    t0 = time.time(); rows = []
    with ProcessPoolExecutor(args.workers) as ex:
        for i, r in enumerate(ex.map(job, tasks, chunksize=6)):
            rows += r
            if i % 120 == 0: print(i, "of", len(tasks), round(time.time() - t0), "s", flush=True)
    name = "robustness_grid_ageing_runs_quick.csv" if args.quick else "robustness_grid_ageing_runs.csv"
    pd.DataFrame(rows).to_csv(RESULTS / name, index=False)
    print("done", len(rows), "runs in", round(time.time() - t0), "s")
