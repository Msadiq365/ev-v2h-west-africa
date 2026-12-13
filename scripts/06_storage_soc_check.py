"""Storage checks of individual ageing models (Section 2.5.2 and Fig. S1).

Outputs: results/model_check_storage_soc_curves.csv (DENSO NMC622, LG MJ1 and NMC 50 Ah B1; 10 to 100% SOC; 25 and 45 degC)
         results/model_check_storage_soc_curves_fine.csv (Fig. S1; 50 to 90% SOC; 20, 27 and 35 degC)
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import RESULTS, load_blast

models = load_blast()
rows = []
for M in ["Nmc811_GrSi_LGM50_5Ah_Battery", "NCA_GrSi_SonyMurata2p5Ah_Battery", "Nmc622_Gr_DENSO50Ah_Battery", "NMC_Gr_50Ah_B1"]:
    for T in (20, 27, 35):
        for s in (0.5, 0.6, 0.7, 0.8, 0.9):
            c = getattr(models, M)()
            t = np.arange(0, 10 * 365 * 86400 + 1, 86400.)
            c.simulate_battery_life({"Time_s": t, "SOC": np.full(len(t), s), "Temperature_C": np.full(len(t), float(T))})
            rows.append(dict(model=M, T=T, soc=s, fade=100 * (1 - c.outputs["q"][-1])))
df = pd.DataFrame(rows); df.to_csv(RESULTS / "model_check_storage_soc_curves_fine.csv", index=False)
print(df.pivot_table(index=["model", "T"], columns="soc", values="fade").round(2).to_string())

# coarse check of the two unusual models, constant-input mode (one week repeated)
rows = []
for M in ["Nmc622_Gr_DENSO50Ah_Battery", "Nmc811_GrSi_LGMJ1_4Ah_Battery", "NMC_Gr_50Ah_B1"]:
    for T in (25, 45):
        for s in (0.1, 0.3, 0.5, 0.7, 0.9, 1.0):
            out = {}
            for years in (1, 10):
                th = np.arange(169) * 3600.0
                c = getattr(models, M)()
                c.simulate_battery_life({"Time_s": th, "SOC": np.full(169, s), "Temperature_C": np.full(169, float(T))},
                                        threshold_time=years, is_constant_input=True)
                out[years] = 100 * (1 - c.outputs["q"][-1])
            rows.append(dict(model=M, T=T, soc=s, fade_1y=out[1], fade_10y=out[10]))
R = pd.DataFrame(rows); R.to_csv(RESULTS / "model_check_storage_soc_curves.csv", index=False)
print(R.pivot_table(index=["model", "T"], columns="soc", values="fade_10y").round(2).to_string())
