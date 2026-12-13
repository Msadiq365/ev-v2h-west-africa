"""Section 3.2: commuter profiles at constant pack temperature (25 to 45 degC); break-even temperature of evening V2H.

Outputs: results/v2h_breakeven_screen.csv, v2h_breakeven_deltas.csv, v2h_breakeven_temperatures.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import MODELS, RESULTS, load_blast

models = load_blast()


def prof(knots):
    h = np.arange(0, 24.001, 0.25)
    return h * 3600, np.interp(h, [k[0] for k in knots], [k[1] for k in knots])


SCEN = {
    "baseline_immediate": prof([(0, .9), (7, .9), (8, .8), (17, .8), (18, .7), (20, .9), (24, .9)]),
    "late_charge": prof([(0, .7), (4, .7), (6, .9), (7, .9), (8, .8), (17, .8), (18, .7), (24, .7)]),
    "V2H_floor55": prof([(0, .55), (4, .55), (7, .9), (8, .8), (17, .8), (18, .7), (22, .55), (24, .55)]),
    "V2H_floor40": prof([(0, .40), (4, .40), (7, .9), (8, .8), (17, .8), (18, .7), (22, .40), (24, .40)]),
}


def fade(cls, t, soc, T, years=10):
    c = cls()
    c.simulate_battery_life({"Time_s": t, "SOC": soc, "Temperature_C": np.full(len(t), float(T))},
                            threshold_time=years, is_constant_input=True)
    return 100 * (1 - float(np.asarray(c.outputs["q"])[-1]))


rows = [dict(model=m, chemistry=c, vintage=v, T_C=T, scenario=sc, fade10y_pct=fade(getattr(models, m), t, s, T))
        for m, (c, v) in MODELS.items() for T in (25, 30, 35, 40, 45) for sc, (t, s) in SCEN.items()]
res = pd.DataFrame(rows)
res.to_csv(RESULTS / "v2h_breakeven_screen.csv", index=False)

w = res.pivot_table(index=["chemistry", "vintage", "model", "T_C"], columns="scenario", values="fade10y_pct")
for sc in ["late_charge", "V2H_floor55", "V2H_floor40"]:
    w["d_" + sc] = w[sc] - w["baseline_immediate"]          # negative = less fade than baseline
d = w[["baseline_immediate", "d_late_charge", "d_V2H_floor55", "d_V2H_floor40"]]
d.reset_index().to_csv(RESULTS / "v2h_breakeven_deltas.csv", index=False)


def breakeven(sub, col):
    T = sub.index.get_level_values("T_C").values; y = sub[col].values
    if (y < 0).all(): return "helps at all T (25-45)"
    if (y > 0).all(): return "harms at all T (25-45)"
    for i in range(len(T) - 1):
        if y[i] > 0 and y[i + 1] <= 0:
            return round(T[i] + (T[i + 1] - T[i]) * y[i] / (y[i] - y[i + 1]), 1)
    return "mixed"


out = [dict(chemistry=c, vintage=v, model=m, Tstar_V2H_floor55=breakeven(s, "d_V2H_floor55"),
            Tstar_V2H_floor40=breakeven(s, "d_V2H_floor40"), dfade45_floor55=s["d_V2H_floor55"].values[-1],
            dfade45_floor40=s["d_V2H_floor40"].values[-1])
       for (c, v, m), s in d.groupby(level=["chemistry", "vintage", "model"])]
be = pd.DataFrame(out); be.to_csv(RESULTS / "v2h_breakeven_temperatures.csv", index=False); print(be.to_string())
