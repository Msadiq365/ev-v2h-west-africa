# Charging strategy, vehicle-to-home and EV battery ageing in West African heat

Code and data for the article:

> M. Sadiq, B.I. Kunya, M.N. Yahaya, A.U. Alkali. *Charging strategy, vehicle-to-home operation and electric vehicle battery ageing in hot climates: a multi-model assessment for West Africa.* Submitted to Journal of Energy Storage (2026).

The study combines hourly NASA POWER weather for eight West African and two European cities with a two-node thermal model of a parked car, and runs 12 published battery ageing models (NREL BLAST-Lite 1.1.3) over 10 years under five daily charging profiles. It asks whether late charging and vehicle-to-home (V2H) operation extend or shorten battery life, and how the answer depends on climate and on the ageing model.

## Contents

```
src/common.py                    paths, ageing model list, charging profiles, thermal parameters, thermal model,
                                 BLAST-Lite loader
scripts/00_fetch_weather.py      download hourly NASA POWER weather (15 cities, 2019-2023)
scripts/01_soc_leverage_screen.py   storage fade at 50% vs 90% SOC, 25/35/45 degC          -> Fig. 3
scripts/02_breakeven_screen.py   commuter profiles at constant temperature; V2H break-even    -> Section 3.2
scripts/03_pack_temperature_grid.py  hourly pack temperature, 120 series                    -> Fig. 2
scripts/04_ageing_grid.py        10-year ageing, 3,600 runs (about 25 min on 2 cores)
scripts/05_summarise.py          fade changes and city summaries, 12 and 10 models           -> Figs 4-6, Section 3
scripts/06_storage_soc_check.py  storage checks of individual models                         -> Section 2.5.2, Fig. S1
scripts/07_kul_tau_fits.py       pack time constant from KU Leuven parking data (dataset not included) -> Table S2
scripts/08_figures.py            Figures 1-6 and S1

data/weather_all_cities.csv      hourly T2M, ALLSKY_SFC_SW_DWN, WS2M, local solar time (output of script 00)
data/pack_T_grid.npz             hourly pack temperature series (output of script 03)
results/                         every table the paper uses, and results/figures/
```

`results/robustness_grid_deltas.csv` is Supplementary Data S1: one row per ageing model, city, vehicle, thermal set and pavement-heating coefficient, with 10-year fade for each profile and the fade changes `d_late` and `d_V2H` (percentage points; negative means less fade).

## Reproducing the results

```bash
pip install -r requirements.txt
python scripts/00_fetch_weather.py          # optional: data/weather_all_cities.csv is included
python scripts/01_soc_leverage_screen.py
python scripts/02_breakeven_screen.py
python scripts/03_pack_temperature_grid.py
python scripts/04_ageing_grid.py            # add --quick for a one-city check first
python scripts/05_summarise.py
python scripts/06_storage_soc_check.py
python scripts/08_figures.py
```

All scripts read and write relative to the repository folder, so they can be run from anywhere.

**Installing BLAST-Lite.** `blast-lite==1.1.3` declares Python 3.9 to 3.12 and pins `numpy<2`. On a newer Python, install it with `pip install --no-deps --ignore-requires-python blast-lite==1.1.3` and add `numpy pandas scipy matplotlib` separately. `src/common.py` makes two compatibility adjustments that do not touch the ageing equations: it aliases `np.trapz` to `np.trapezoid` (removed in NumPy 2) and, if they are missing, replaces BLAST-Lite's optional weather-download dependencies (`h5pyd`, `geopy`, `rex`) with empty placeholders.

**Checked reproduction.** Before release, scripts 01, 02, 03, 05 and 06 and a one-city run of script 04 were rerun from this folder and compared with the results reported in the paper: all outputs matched exactly.

## Data sources and licences

- **Code:** MIT licence (see `LICENSE`).
- **Results produced by this study** (`results/`, `data/pack_T_grid.npz`): CC BY 4.0. Please cite the article.
- **Weather:** NASA Langley Research Center POWER Project, https://power.larc.nasa.gov/. NASA POWER data are freely available; please acknowledge and cite them as the POWER project requests.
- **KU Leuven Tesla Model S data** (used by script 07 only): Yasko et al., *Sci. Data* 12, 1878 (2025), https://doi.org/10.1038/s41597-025-06148-5. The dataset is not redistributed here; download it from the source given in that article.
- **Ageing models:** BLAST-Lite 1.1.3 (https://github.com/NatLabRockies/BLAST-Lite) and the laboratory datasets listed in the article's Supplementary Table S1.

## Notes on the models

- The DENSO NMC622 model averages temperature and SOC over each simulated day before evaluating its rates; the other 11 models evaluate rates hourly and average the rates. For DENSO, only daily means matter.
- The DENSO NMC622 and LG MJ1 models behave unusually under storage (Section 2.5.2 of the article). Headline results are reported with all 12 models and without these two.

## Contact

Muawiya Sadiq, Department of Mechanical Engineering, Federal University of Technology Babura, Nigeria. msadiq.mec@futb.edu.ng
