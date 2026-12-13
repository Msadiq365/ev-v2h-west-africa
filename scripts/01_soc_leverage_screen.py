"""Fig. 3 data: 10-year storage fade at 50% and 90% SOC, at 25, 35 and 45 degC, for each ageing model.

Output: results/soc_leverage_screen.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import MODELS, RESULTS, load_blast

models = load_blast()


def storage_fade(cls, soc, T, years=10):
    t = np.arange(24 * 7 + 1) * 3600.0          # one week of constant input, repeated by BLAST-Lite
    c = cls()
    c.simulate_battery_life({"Time_s": t, "SOC": np.full(len(t), soc), "Temperature_C": np.full(len(t), float(T))},
                            threshold_time=years, is_constant_input=True)
    return 100 * (1 - float(np.asarray(c.outputs["q"])[-1]))


rows = []
for name, (chem, vin) in MODELS.items():
    cls = getattr(models, name)
    for T in (25, 35, 45):
        lo, hi = storage_fade(cls, .5, T), storage_fade(cls, .9, T)
        rows.append(dict(model=name, chemistry=chem, vintage=vin, T_C=T, fade_10y_soc50_pct=lo,
                         fade_10y_soc90_pct=hi, saving_pp=hi - lo, ratio_90_over_50=hi / lo))
df = pd.DataFrame(rows)
df.to_csv(RESULTS / "soc_leverage_screen.csv", index=False)
print(df.pivot_table(index="model", columns="T_C", values="saving_pp").round(2))
