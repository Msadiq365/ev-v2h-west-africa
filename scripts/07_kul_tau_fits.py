"""Table S2: pack time constant from KU Leuven Tesla Model S parking sessions (Yasko et al., 2025).

Download the dataset 'BEV energy dynamic data' (Sci. Data 12, 1878; doi:10.1038/s41597-025-06148-5) and pass the
folder that holds its 'parking sessions' CSV files:
    python scripts/07_kul_tau_fits.py "path/to/BEV energy dynamic data_V2/parking sessions"
Output: results/kul_parking_tau_fits.csv
"""
import glob, os, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import RESULTS

warnings.filterwarnings("ignore")
folder = sys.argv[1]
cols = ["Timestamp", "BMSminPackTemperature", "BMSmaxPackTemperature", "VCFRONT_tempAmbient",
        "RawBattCurrent132", "ChargeLinePower264"]


def sim(Tb0, Ta, tau_h, b, dt_h=5 / 60):
    Tb = np.empty(len(Ta)); x = Tb0
    for i, a in enumerate(Ta):
        Tb[i] = x; x += dt_h * ((a + b) - x) / tau_h
    return Tb


fits = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    try:
        d = pd.read_csv(f, usecols=lambda c: c in cols, parse_dates=["Timestamp"])
    except Exception:
        continue
    if len(d) < 600: continue
    d = d.set_index("Timestamp").resample("5min").mean()
    d["Tb"] = d[["BMSminPackTemperature", "BMSmaxPackTemperature"]].mean(1); d["Ta"] = d["VCFRONT_tempAmbient"]
    d = d.dropna(subset=["Tb", "Ta"])
    if len(d) < 36: continue                                        # at least 3 h
    if d.ChargeLinePower264.abs().max() > 0.1 or d.RawBattCurrent132.abs().max() > 3: continue   # no charging or loads
    Ta, Tb = d.Ta.values, d.Tb.values
    if abs(Tb[0] - Ta[:6].mean()) < 3: continue                    # need a gap to see the time constant
    r = least_squares(lambda p: sim(Tb[0], Ta, p[0], p[1]) - Tb, x0=[10, 0], bounds=([0.5, -10], [200, 10]))
    fits.append(dict(file=os.path.basename(f), hours=len(d) / 12, gap0=Tb[0] - Ta[:6].mean(), tau_h=r.x[0],
                     bias_K=r.x[1], rmse_K=np.sqrt(np.mean(r.fun ** 2))))
F = pd.DataFrame(fits); F.to_csv(RESULTS / "kul_parking_tau_fits.csv", index=False)
good = F[F.rmse_K < 0.5]
print(len(F), "sessions;", len(good), "with RMSE < 0.5 K; median tau", round(good.tau_h.median(), 1), "h, IQR",
      good.tau_h.quantile([.25, .75]).round(1).tolist())
