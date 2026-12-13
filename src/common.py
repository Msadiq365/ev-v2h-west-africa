"""Shared settings: paths, ageing models, charging profiles, thermal parameters and the BLAST-Lite loader."""
import sys
import types
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"

# ---------------------------------------------------------------- ageing models
MODELS = {  # BLAST-Lite class: (chemistry, vintage as grouped by Wu et al. 2026)
    "Lfp_Gr_SonyMurata3Ah_Battery": ("LFP", "old"),
    "Lfp_Gr_250AhPrismatic": ("LFP", "new"),
    "Nmc111_Gr_Sanyo2Ah_Battery": ("NMC", "old"),
    "Nmc111_Gr_Kokam75Ah_Battery": ("NMC", "old"),
    "NMC_Gr_75Ah_A": ("NMC", "new"),
    "NMC_Gr_50Ah_B1": ("NMC", "new"),
    "NMC_Gr_50Ah_B2": ("NMC", "new"),
    "Nmc811_GrSi_LGMJ1_4Ah_Battery": ("NMC", "new"),
    "Nmc622_Gr_DENSO50Ah_Battery": ("NMC", "new"),
    "Nmc811_GrSi_LGM50_5Ah_Battery": ("NMC", "new"),
    "Nca_Gr_Panasonic3Ah_Battery": ("NCA", "old"),
    "NCA_GrSi_SonyMurata2p5Ah_Battery": ("NCA", "new"),
}
EXCLUDED_IN_10_MODEL_SET = ["Nmc622_Gr_DENSO50Ah_Battery", "Nmc811_GrSi_LGMJ1_4Ah_Battery"]


def load_blast():
    """Import BLAST-Lite 1.1.3 and return its `models` module.

    Two compatibility shims, neither of which touches the ageing equations:
    - np.trapz is aliased to np.trapezoid (np.trapz was removed in NumPy 2);
    - the optional weather-download dependencies (h5pyd, geopy, rex) are replaced by
      empty placeholders if they are not installed, because this study does not use them.
    """
    for m in ["h5pyd", "geopy", "geopy.geocoders", "rex"]:
        try:
            __import__(m)
        except ImportError:
            sys.modules[m] = types.ModuleType(m)
    if not hasattr(sys.modules["geopy.geocoders"], "Nominatim"):
        sys.modules["geopy.geocoders"].Nominatim = object
    for name in ("NSRDBX", "WindX"):
        if not hasattr(sys.modules["rex"], name):
            setattr(sys.modules["rex"], name, object)
    if not hasattr(np, "trapz"):
        np.trapz = np.trapezoid
    warnings.filterwarnings("ignore")
    from blast import models
    return models


# ---------------------------------------------------------------- charging profiles
# (hour, SOC) break points; SOC is linear between them and repeats every day (Table 3)
PROFILES = {
    "commute": {
        "baseline_immediate": [(0, .9), (7, .9), (8, .8), (17, .8), (18, .7), (20, .9), (24, .9)],
        "late_charge": [(0, .7), (4, .7), (6, .9), (7, .9), (8, .8), (17, .8), (18, .7), (24, .7)],
        "V2H_floor55": [(0, .55), (4, .55), (7, .9), (8, .8), (17, .8), (18, .7), (22, .55), (24, .55)],
    },
    "home": {
        "baseline_immediate": [(0, .9), (24, .9)],
        "V2H_day55": [(0, .55), (1, .55), (5, .9), (10, .9), (14, .55), (24, .55)],
    },
}


def hourly_soc(knots, n_hours):
    """SOC at the middle of each hour, tiled over n_hours."""
    h = np.arange(24) + 0.5
    day = np.interp(h, [k[0] for k in knots], [k[1] for k in knots])
    return np.tile(day, n_hours // 24)


# ---------------------------------------------------------------- thermal parameters (Table 2)
_MB = 182000 * 60 / 22.1                 # pack heat capacity scaled from 22.1 kWh to 60 kWh (J/K)
_S = (60 / 22.1) ** (2 / 3)              # surface-area scaling for pack conductances
THERMAL_SETS = {
    "NREL": dict(C_b=_MB, G_ab=4.343 * _S, G_bc=3.468 * _S, C_c=101771, G_ac=22.6, tauA=0.74),
    "KUL": dict(C_b=_MB, G_ab=_MB / (4.8 * 3600) - 3.468 * _S, G_bc=3.468 * _S, C_c=101771, G_ac=22.6, tauA=0.74),
}
PAVEMENT_COEFFS = [0.0, 0.0075, 0.015]   # K per W/m2
CITIES = ["Kano", "Katsina", "Kaduna", "Abuja", "Lagos", "Ibadan", "Port_Harcourt", "Khartoum", "Madrid", "Amsterdam"]


def pack_temperature(Ta, I, p, schedule, dt=600):
    """Hourly pack temperature from the two-node cabin-battery model (Equations 1 to 3).

    Ta: hourly air temperature (degC); I: hourly global horizontal irradiance (W/m2);
    p: thermal parameter dict with 'a_under' (pavement-heating coefficient) added;
    schedule: 'commute' (cabin held at 22 degC in the driving hours 07 and 17) or 'home'.
    Explicit Euler at dt seconds, weather held constant within each hour.
    """
    n = len(Ta)
    Tb = np.empty(n)
    tb = tc = float(Ta[0])
    k = int(3600 / dt)
    for i in range(n):
        h = i % 24
        ta, irr = Ta[i], I[i]
        driving = (h in (7, 17)) if schedule == "commute" else False
        tu = ta + p["a_under"] * irr
        for _ in range(k):
            if driving:
                tc = 22.0
            else:
                tc += dt * (p["tauA"] * irr - p["G_ac"] * (tc - ta) - p["G_bc"] * (tc - tb)) / p["C_c"]
            tb += dt * (-p["G_ab"] * (tb - tu) - p["G_bc"] * (tb - tc)) / p["C_b"]
        Tb[i] = tb
    return Tb
