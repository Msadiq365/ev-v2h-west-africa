"""Draw Figures 1 to 6 and S1 of the paper from the results files (plain matplotlib).

Inputs: data/weather_all_cities.csv, data/pack_T_grid.npz, results/robustness_grid_deltas.csv,
        results/soc_leverage_screen.csv, results/model_check_storage_soc_curves_fine.csv
Outputs: results/figures/fig1 ... fig6, figS1 (PNG, 400 dpi, 183 mm wide)
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, Polygon
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from common import DATA, EXCLUDED_IN_10_MODEL_SET as EXCL, FIGURES, RESULTS

FIGURES.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "normal", "axes.titlelocation": "left", "legend.frameon": False,
                     "savefig.dpi": 400, "savefig.bbox": "tight", "pdf.fonttype": 42, "xtick.direction": "out",
                     "ytick.direction": "out"})
GREY = "#6B6B6B"


def letter(ax, s, dx=-0.18, dy=1.02):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")


def cue(ax, text, loc):
    x, ha = (0.02, "left") if "left" in loc else (0.98, "right")
    y, va = (0.03, "bottom") if "lower" in loc else (0.97, "top")
    ax.text(x, y, text, transform=ax.transAxes, fontsize=8, color=GREY, ha=ha, va=va)


names = {"Port_Harcourt": "Port Harcourt"}
d = pd.read_csv(RESULTS / "robustness_grid_deltas.csv")

# ================================================================ Figure 1: study design
fig = plt.figure(figsize=(7.2, 4.5))
gsF = fig.add_gridspec(2, 2, height_ratios=[0.5, 1], width_ratios=[1.1, 1], hspace=0.22, wspace=0.28,
                       left=0.02, right=0.98, top=0.97, bottom=0.09)
axF = fig.add_subplot(gsF[0, :]); axF.axis("off"); axF.set_xlim(0, 100); axF.set_ylim(0, 20)
boxes = [("Weather", "NASA POWER\n2019–2023, 10 cities", "#deebf7"),
         ("Pack temperature", "two-node thermal model\n2 thermal sets ×\n3 pavement values", "#fdd0a2"),
         ("Charging schedule", "state of charge\nby hour (panel c)", "#e5f5e0"),
         ("Battery ageing", "BLAST-Lite 1.1.3\n12 models, 10 years", "#efedf5"),
         ("Fade change", "schedule minus\nbaseline", "#f0f0f0")]
xs = np.linspace(1, 81, 5); bw = 17.5
for x, (t, s, c) in zip(xs, boxes):
    axF.add_patch(FancyBboxPatch((x, 1.5), bw, 16, boxstyle="round,pad=0.3,rounding_size=1.2", fc=c, ec=GREY, lw=0.8))
    axF.text(x + bw / 2, 14.6, t, ha="center", va="center", fontsize=8, fontweight="bold")
    axF.text(x + bw / 2, 7.4, s, ha="center", va="center", fontsize=7)
for x in xs[:-1]:
    axF.annotate("", xy=(x + bw + 2.3, 9.5), xytext=(x + bw + 0.5, 9.5), arrowprops=dict(arrowstyle="-|>", lw=1.0))
axF.text(0, 21, "a", fontsize=10, fontweight="bold", va="top")
axC = fig.add_subplot(gsF[1, 0]); axC.axis("off"); axC.set_xlim(0, 100); axC.set_ylim(0, 70); axC.set_aspect("equal")
axC.add_patch(Rectangle((2, 2), 96, 9, fc="#bdbdbd", ec="none", hatch="////", alpha=0.6))
axC.text(4, -1.5, "pavement", fontsize=7, ha="left", va="center")
axC.add_patch(Polygon([[14, 17], [86, 17], [88, 30], [70, 31], [60, 44], [32, 44], [22, 31], [12, 30]], closed=True, fc="#f7f7f7", ec="#252525", lw=1.2))
axC.add_patch(Polygon([[34, 42], [58, 42], [66, 32], [27, 32]], closed=True, fc="#c6dbef", ec="#252525", lw=0.8))
for xw in (28, 72): axC.add_patch(Circle((xw, 15), 5, fc="#525252", ec="black"))
axC.add_patch(Rectangle((30, 18.2), 40, 4.6, fc="#b2182b", ec="black", lw=0.8))
axC.text(40, 20.5, "battery", fontsize=7, ha="center", va="center", color="white", fontweight="bold")
axC.add_patch(Circle((8, 61), 4.5, fc="#fec44f", ec="#d95f0e", lw=0.8))
for ang in np.linspace(0, 2 * np.pi, 9)[:-1]:
    axC.plot([8 + 5.8 * np.cos(ang), 8 + 7.8 * np.cos(ang)], [61 + 5.8 * np.sin(ang), 61 + 7.8 * np.sin(ang)], color="#d95f0e", lw=0.8)
axC.annotate("", xy=(37, 39), xytext=(14, 56), arrowprops=dict(arrowstyle="-|>", color="#d95f0e", lw=1.2))
axC.annotate("", xy=(6, 11.5), xytext=(7, 53), arrowprops=dict(arrowstyle="-|>", color="#d95f0e", lw=1.0, ls=(0, (3, 2))))
axC.text(19, 50, "sunlight $I$", fontsize=7, color="#a63603", ha="left")
def node(x, y, t, c):
    axC.add_patch(Circle((x, y), 3.3, fc="white", ec=c, lw=1.3, zorder=4)); axC.text(x, y, t, fontsize=7, ha="center", va="center", zorder=5)
def link(p, q, lab, lp):
    axC.plot([p[0], q[0]], [p[1], q[1]], color="black", lw=0.9, zorder=3); axC.text(*lp, lab, fontsize=7, ha="left", va="center")
node(46, 37, "$T_c$", "#2171b5"); node(88, 42, "$T_a$", "#525252"); node(58, 20.5, "$T_b$", "#b2182b"); node(92, 6.5, "$T_u$", "#525252")
link((49.3, 37.4), (84.7, 41.6), "$G_{ac}$", (70, 43.5)); link((47.5, 34), (56.5, 23.5), "$G_{bc}$", (53.5, 30))
link((61.2, 19.8), (89, 7.5), "$G_{ab}$", (76, 16.5))
axC.text(99, 69, "$T_c$ cabin, $T_b$ battery\n$T_a$ air, $T_u$ under car\n$T_u = T_a + a\\,I$", fontsize=7, ha="right", va="top")
axC.text(0, 71, "b", fontsize=10, fontweight="bold", va="top")
sched = {"Commuter car": [("Charge on arrival (baseline)", [(0, .9), (7, .9), (8, .8), (17, .8), (18, .7), (20, .9), (24, .9)], "#252525", "-"),
                          ("Late charging", [(0, .7), (4, .7), (6, .9), (7, .9), (8, .8), (17, .8), (18, .7), (24, .7)], "#2171b5", "--"),
                          ("Evening V2H to 55%", [(0, .55), (4, .55), (7, .9), (8, .8), (17, .8), (18, .7), (22, .55), (24, .55)], "#a63603", ":")],
         "Home car": [("Held at 90% (baseline)", [(0, .9), (24, .9)], "#252525", "-"),
                      ("Midday V2H to 55%", [(0, .55), (1, .55), (5, .9), (10, .9), (14, .55), (24, .55)], "#a63603", ":")]}
sub = gsF[1, 1].subgridspec(2, 1, hspace=0.3)
axs = [fig.add_subplot(sub[i]) for i in range(2)]
for ax, (k, L) in zip(axs, sched.items()):
    if k == "Commuter car":
        ax.axvspan(8, 17, color="#f0f0f0", lw=0); ax.text(12.5, 86, "at work", fontsize=7, ha="center", va="bottom", color=GREY)
    for nm, kn, c, ls in L:
        x, y = zip(*kn); ax.plot(x, np.array(y) * 100, color=c, ls=ls, lw=1.6, label=nm)
    ax.set_xlim(0, 24); ax.set_ylim(18 if k == "Commuter car" else 25, 97); ax.set_yticks([55, 70, 90]); ax.set_xticks([0, 6, 12, 18, 24])
    ax.set_title(k, fontsize=8); ax.legend(loc="lower right", fontsize=7, handlelength=2.2, borderaxespad=0.1, labelspacing=0.2)
    ax.set_ylabel("SOC (%)")
axs[0].tick_params(labelbottom=False); axs[1].set_xlabel("Hour of day")
axs[0].text(-0.2, 1.22, "c", transform=axs[0].transAxes, fontsize=10, fontweight="bold", va="top")
fig.savefig(FIGURES / "fig1_study_design_schematic.png"); plt.close(fig)

# ================================================================ Figure 2: daily cycle
wx = pd.read_csv(DATA / "weather_all_cities.csv")
z = np.load(DATA / "pack_T_grid.npz")
hr = pd.to_datetime(wx[wx.city == "Kano"].time_lst).dt.hour.values
c4 = ["Khartoum", "Kano", "Lagos", "Amsterdam"]; stats = {}
for c in c4:
    air = pd.Series(wx[wx.city == c].T2M.values).groupby(hr).mean().values
    packs = np.array([pd.Series(z[f"{c}|home_{t}_a{a}"]).groupby(hr).mean().values for t in ["KUL", "NREL"] for a in ["0.0", "0.0075", "0.015"]])
    stats[c] = dict(air=air, pmin=packs.min(0), pmax=packs.max(0), pmean=packs.mean(0), night=packs[:, 0:6].mean(1), peak=packs.max(1))
h = np.arange(24); PC = "#b2182b"; AC = "#4d4d4d"
ttl = {"Khartoum": "Khartoum (Sudan)", "Kano": "Kano (northern Nigeria)", "Lagos": "Lagos (southern Nigeria)", "Amsterdam": "Amsterdam (reference)"}
fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.6), sharex=True, sharey=True)
for ax, c, L in zip(axes.flat, c4, "abcd"):
    s = stats[c]
    ax.axvspan(4, 6, color="#9ecae1", alpha=0.35, lw=0); ax.axvspan(10, 14, color="#fdd0a2", alpha=0.45, lw=0)
    ax.fill_between(h, s["pmin"], s["pmax"], color=PC, alpha=0.2, lw=0)
    ax.plot(h, s["pmean"], color=PC, lw=1.8); ax.plot(h, s["air"], color=AC, lw=1.4, ls="--")
    ax.set_title(ttl[c]); letter(ax, L, dx=-0.16 if L in "ac" else -0.06)
    ax.set_xticks([0, 6, 12, 18, 24]); ax.set_xlim(0, 23)
axes[0, 0].set_ylim(5, 50)
for ax in axes[1]: ax.set_xlabel("Hour of day (local time)")
for ax in axes[:, 0]: ax.set_ylabel("Temperature (°C)")
a = axes[0, 0]; s = stats["Khartoum"]
a.text(0.5, s["pmax"][0] + 1.5, "Parked pack", color=PC, fontsize=8, ha="left", va="bottom")
a.text(20.5, s["air"][20] - 4.5, "Air", color=AC, fontsize=8, ha="center")
a.text(5, 48.5, "late\ncharge", fontsize=7, ha="center", va="top", color="#2171b5")
a.text(12, 48.5, "midday\nV2H", fontsize=7, ha="center", va="top", color="#a63603")
pk = s["pmax"].argmax(); a.plot(pk, s["pmax"][pk], marker="o", ms=10, mfc="none", mec="black", mew=1.0)
a.annotate("Peak %.0f–%.0f °C,\n2–3 h after air" % (s["peak"].min(), s["peak"].max()), (pk + 0.5, s["pmax"][pk] + 0.8),
           xytext=(17.3, 47.3), fontsize=7, ha="left", va="center", arrowprops=dict(arrowstyle="->", lw=0.7))
for ax, c in [(axes[0, 1], "Kano"), (axes[1, 0], "Lagos"), (axes[1, 1], "Amsterdam")]:
    s = stats[c]
    ax.annotate("", xy=(2.5, s["pmax"][2] + 0.5), xytext=(2.5, s["pmin"][2] - 0.5), arrowprops=dict(arrowstyle="-", lw=2.5, color="black"))
    ax.text(0.5, s["pmax"][2] + 2.0, "night %.0f–%.0f °C" % (s["night"].min(), s["night"].max()), fontsize=7, ha="left", fontweight="bold", va="bottom")
ak = axes[0, 1]; s = stats["Kano"]
ak.annotate("", xy=(6.2, s["pmean"][6]), xytext=(6.2, s["air"][6]), arrowprops=dict(arrowstyle="<->", lw=0.7))
ak.annotate("pack stays ~%.0f K\nabove air at dawn" % (s["pmean"][5] - s["air"][5]), (6.5, (s["pmean"][6] + s["air"][6]) / 2), xytext=(15.5, 14),
            fontsize=7, ha="center", va="center", arrowprops=dict(arrowstyle="->", lw=0.7))
fig.tight_layout(h_pad=0.8, w_pad=0.6)
fig.savefig(FIGURES / "fig2_diurnal_air_and_pack_temperature.png"); plt.close(fig)

# ================================================================ Figure 3: SOC leverage
sl = pd.read_csv(RESULTS / "soc_leverage_screen.csv")
lab = {"Lfp_Gr_250AhPrismatic": "LFP 250 Ah prismatic (2019)", "Lfp_Gr_SonyMurata3Ah_Battery": "LFP Sony-Murata 3 Ah (2018)",
       "NCA_GrSi_SonyMurata2p5Ah_Battery": "NCA Sony-Murata 2.5 Ah Gr-Si (2023)", "Nca_Gr_Panasonic3Ah_Battery": "NCA Panasonic 3 Ah (2018)",
       "NMC_Gr_50Ah_B1": "NMC 50 Ah B1 (2020)", "NMC_Gr_50Ah_B2": "NMC 50 Ah B2 (2020)", "NMC_Gr_75Ah_A": "NMC 75 Ah A (2019)",
       "Nmc622_Gr_DENSO50Ah_Battery": "NMC622 DENSO 50 Ah (2021)", "Nmc811_GrSi_LGM50_5Ah_Battery": "NMC811 LG M50 Gr-Si (2021)",
       "Nmc811_GrSi_LGMJ1_4Ah_Battery": "NMC811 LG MJ1 Gr-Si (2020)", "Nmc111_Gr_Kokam75Ah_Battery": "NMC111 Kokam 75 Ah (2017)",
       "Nmc111_Gr_Sanyo2Ah_Battery": "NMC111 Sanyo 2 Ah (2014)"}
P = sl.pivot(index="model", columns="T_C", values="saving_pp"); chem = sl.groupby("model").chemistry.first()
rows = []
for ch in ["LFP", "NCA", "NMC"]:
    rows += list(P.loc[chem[chem == ch].index].sort_values(45).index)
ypos = {}; y = 0; prev = None
for m in rows[::-1]:
    if prev is not None and chem[m] != prev: y += 0.6
    ypos[m] = y; y += 1; prev = chem[m]
Tcol = {25: "#fdae6b", 35: "#e6550d", 45: "#7f2704"}; Tmk = {25: "o", 35: "s", 45: "^"}
fig, ax = plt.subplots(figsize=(7.2, 3.5))
ax.axvspan(-6, 0, color="#e0e0e0", alpha=0.5, lw=0, zorder=0)
for m in rows:
    v = P.loc[m]; ax.plot([v.min(), v.max()], [ypos[m]] * 2, color="#bdbdbd", lw=1.2, zorder=1)
    for T in (25, 35, 45): ax.plot(v[T], ypos[m], marker=Tmk[T], ms=5.5, color=Tcol[T], mec="white", mew=0.5, ls="none", zorder=3)
ax.axvline(0, color="black", lw=0.8)
ax.set_yticks([ypos[m] for m in rows]); ax.set_yticklabels([lab[m] for m in rows])
for t, m in zip(ax.get_yticklabels(), rows):
    if m in EXCL: t.set_fontweight("bold")
ax.set_xlabel("Extra 10-year storage fade at 90% vs 50% state of charge (percentage points)"); ax.set_xlim(-6, 44); ax.margins(y=0.03)
ax.legend(handles=[Line2D([], [], marker=Tmk[T], color=Tcol[T], ls="none", ms=5.5, label=f"{T} °C") for T in (25, 35, 45)],
          loc="upper right", title="Storage temperature", fontsize=7, title_fontsize=7, ncol=3, columnspacing=0.8, handletextpad=0.2)
m = "Nmc622_Gr_DENSO50Ah_Battery"; ax.plot(P.loc[m, 45], ypos[m], marker="o", ms=12, mfc="none", mec="black", mew=1.0, zorder=4)
ax.annotate("Only model that ages less\nat 90% than at 50%", (P.loc[m, 45] + 0.6, ypos[m] + 0.25), xytext=(16, ypos[m] + 1.6), fontsize=7, va="center",
            arrowprops=dict(arrowstyle="->", lw=0.7, connectionstyle="arc3,rad=0.15"))
m = "Nmc811_GrSi_LGMJ1_4Ah_Battery"
ax.annotate("Flat: 59–73% fade at any\nstate of charge", (P.loc[m, 45] + 0.6, ypos[m]), xytext=(13, ypos[m] - 0.1), fontsize=7, va="center",
            arrowprops=dict(arrowstyle="->", lw=0.7))
m = "Nmc111_Gr_Sanyo2Ah_Battery"; mk_ = "Nmc111_Gr_Kokam75Ah_Battery"
ax.annotate("×%.0f from 25 to 45 °C" % (P.loc[m, 45] / P.loc[m, 25]), (P.loc[m, 45], ypos[m] + 0.3), xytext=(39.5, ypos[mk_] + 0.9),
            fontsize=7, va="center", ha="center", arrowprops=dict(arrowstyle="->", lw=0.7))
fig.tight_layout(); fig.savefig(FIGURES / "fig3_soc_leverage_by_model.png"); plt.close(fig)

# ================================================================ Figure 4: late charging by city
cm = d[d.schedule == "commute"]
order4 = ["Khartoum", "Katsina", "Kano", "Kaduna", "Abuja", "Ibadan", "Lagos", "Port_Harcourt", "Madrid", "Amsterdam"]
grp = {"Khartoum": "Sahel", "Katsina": "Sahel", "Kano": "Sahel", "Kaduna": "Savanna", "Abuja": "Savanna",
       "Ibadan": "South", "Lagos": "South", "Port_Harcourt": "South", "Madrid": "Europe", "Amsterdam": "Europe"}
gsty = {"Sahel": ("#d94801", "o"), "Savanna": ("#6a51a3", "D"), "South": ("#08519c", "s"), "Europe": ("#525252", "^")}
def summ(df):
    g = df.groupby(["city", "thermal", "a"])
    s = pd.DataFrame({"med": g.d_late.median(), "n": g.d_late.apply(lambda v: (v < 0).sum())}).reset_index()
    return s.groupby("city").agg(med_mean=("med", "mean"), med_lo=("med", "min"), med_hi=("med", "max"),
                                 n_lo=("n", "min"), n_hi=("n", "max"), n_mean=("n", "mean"))
S12 = summ(cm); S10 = summ(cm[~cm.model.isin(EXCL)])
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True, gridspec_kw=dict(width_ratios=[1.15, 1]))
yy = np.arange(len(order4))[::-1].astype(float); Y = dict(zip(order4, yy))
for ax in axes: ax.axhspan(Y["Port_Harcourt"] - 0.45, Y["Khartoum"] + 0.45, color="#fdd0a2", alpha=0.25, lw=0, zorder=0)
for i, c in enumerate(order4):
    col, mk = gsty[grp[c]]
    for S, off, fill in [(S12, 0.13, col), (S10, -0.13, "white")]:
        r = S.loc[c]
        axes[0].plot([r.med_lo, r.med_hi], [yy[i] + off] * 2, color=col, lw=1.2)
        axes[0].plot(r.med_mean, yy[i] + off, marker=mk, ms=5, mfc=fill, mec=col, mew=1.1, ls="none")
        axes[1].plot([r.n_lo, r.n_hi], [yy[i] + off] * 2, color=col, lw=1.2)
        axes[1].plot(r.n_mean, yy[i] + off, marker=mk, ms=5, mfc=fill, mec=col, mew=1.1, ls="none")
axes[0].axvline(0, color="black", lw=0.8)
axes[0].set_yticks(yy); axes[0].set_yticklabels([names.get(c, c) for c in order4])
for t, c in zip(axes[0].get_yticklabels(), order4):
    if c in ("Khartoum", "Amsterdam"): t.set_fontweight("bold")
axes[0].set_xlabel("Median change in 10-year fade\n(percentage points)"); axes[0].set_xlim(-1.95, 0.95)
axes[1].set_xlabel("Ageing models with less fade"); axes[1].set_xlim(-0.5, 12.5); axes[1].set_xticks([0, 3, 6, 9, 12])
for ax in axes: ax.margins(y=0.04)
axes[0].set_title("Fade change"); axes[1].set_title("Models helped")
cue(axes[0], "← lower = helps", "upper right")
ra = S12.loc["Amsterdam"]
axes[0].plot(ra.med_mean, Y["Amsterdam"] + 0.13, marker="o", ms=12, mfc="none", mec="black", mew=1.0, zorder=5)
axes[0].annotate("Only city where\nthe median worsens", (ra.med_mean + 0.08, Y["Amsterdam"] + 0.3), xytext=(0.12, Y["Kaduna"] - 0.2),
                 fontsize=7, ha="left", va="center", arrowprops=dict(arrowstyle="->", lw=0.7))
rk = S10.loc["Khartoum"]; sc = gsty["Sahel"][0]
axes[0].annotate("Largest saving: %.1f pp\n(%.1f with 10 models)" % (-S12.loc["Khartoum"].med_mean, -rk.med_mean),
                 (rk.med_lo - 0.02, Y["Khartoum"] - 0.25), xytext=(-1.92, Y["Amsterdam"] + 0.5), fontsize=7, ha="left", va="center",
                 color=sc, arrowprops=dict(arrowstyle="->", lw=0.7, color=sc))
xb = 10.0; y_top = Y["Khartoum"] + 0.3; y_bot = Y["Port_Harcourt"] - 0.3
axes[1].plot([xb, xb + 0.3, xb + 0.3, xb], [y_top, y_top, y_bot, y_bot], color="black", lw=0.8)
axes[1].text(xb + 0.6, (y_top + y_bot) / 2, "9 of 12\nin every\nWest African\ncity", fontsize=7, va="center", ha="left", fontweight="bold")
axes[1].legend(handles=[Line2D([], [], marker="o", color=GREY, mfc=GREY, ls="none", ms=5, label="All 12 models"),
                        Line2D([], [], marker="o", color=GREY, mfc="white", ls="none", ms=5, label="10 models")],
               loc="center left", fontsize=7, handletextpad=0.3)
letter(axes[0], "a", dx=-0.42); letter(axes[1], "b", dx=-0.08); fig.tight_layout(w_pad=0.8)
fig.savefig(FIGURES / "fig4_late_charging_by_city.png"); plt.close(fig)

# ================================================================ Figure 5: midday V2H vs pavement heating
w = d[d.schedule == "home"]
cities = ["Khartoum", "Kano", "Katsina", "Lagos", "Port_Harcourt", "Madrid", "Amsterdam"]
style = {"Khartoum": ("#8c2d04", "o", "-"), "Kano": ("#d94801", "s", "-"), "Katsina": ("#f16913", "^", "-"),
         "Lagos": ("#08519c", "o", "--"), "Port_Harcourt": ("#4292c6", "s", "--"), "Madrid": ("#252525", "o", ":"),
         "Amsterdam": ("#737373", "s", ":")}
def cross(x, y):
    for i in range(len(x) - 1):
        if y[i] > 0 >= y[i + 1]: return x[i] + (x[i + 1] - x[i]) * y[i] / (y[i] - y[i + 1])
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True)
store = []; lines = {}
for k, (ax, (title, df)) in enumerate(zip(axes, [("All 12 models", w), ("10 models", w[~w.model.isin(EXCL)])])):
    med = df.groupby(["city", "thermal", "a"]).d_V2H.median().reset_index(); ys, labs, cols = [], [], []
    for c in cities:
        mm = med[med.city == c].pivot(index="a", columns="thermal", values="d_V2H").sort_index()
        x = mm.index.values * 1000; col, mk, ls = style[c]
        ax.fill_between(x, mm.min(axis=1), mm.max(axis=1), color=col, alpha=0.18, lw=0)
        ax.plot(x, mm.mean(axis=1), color=col, marker=mk, ls=ls, lw=1.6, ms=4)
        ys.append(mm.mean(axis=1).values); labs.append(names.get(c, c)); cols.append(col); lines[(k, c)] = (x, mm.mean(axis=1).values)
    ax.axhline(0, color="black", lw=0.8); ax.set_title(title)
    ax.set_xlabel("Pavement heating under car (K per kW/m²)"); ax.set_xticks([0, 7.5, 15]); ax.set_xlim(-0.8, 23)
    store.append((ax, ys, labs, cols))
axes[0].margins(y=0.06); y0, y1 = axes[0].get_ylim(); gap = 0.075 * (y1 - y0)
for ax, ys, labs, cols in store:
    yl = np.array([v[-1] for v in ys]); order = np.argsort(yl); pos = yl.copy()
    for i in range(1, len(order)):
        if pos[order[i]] - pos[order[i - 1]] < gap: pos[order[i]] = pos[order[i - 1]] + gap
    pos = pos - (pos - yl).mean() / 2
    for j in range(len(labs)):
        ax.annotate(labs[j], (15.2, yl[j]), xytext=(16.6, pos[j]), fontsize=7, color=cols[j], va="center",
                    arrowprops=dict(arrowstyle="-", color=cols[j], lw=0.5, shrinkA=0, shrinkB=0))
ax = axes[0]
xb5 = (cross(*lines[(0, "Kano")]) + cross(*lines[(0, "Katsina")])) / 2
ax.plot(xb5, 0, marker="o", ms=11, mfc="none", mec="black", mew=1.1, zorder=5)
ax.annotate("Kano and Katsina\nbreak even at\n≈%.0f K per kW/m²" % xb5, (xb5, -0.12), xytext=(13.0, -1.75), fontsize=7, ha="center", va="center",
            arrowprops=dict(arrowstyle="->", lw=0.7))
kx, ky = lines[(0, "Khartoum")]; kc = style["Khartoum"][0]
ax.annotate("Khartoum: V2H helps\neven with no road heat", (kx[0] + 0.2, ky[0] - 0.08), xytext=(-0.5, -1.0), fontsize=7, color=kc, ha="left", va="center",
            arrowprops=dict(arrowstyle="->", color=kc, lw=0.7))
ax = axes[1]; kx, ky = lines[(1, "Khartoum")]; ax_, ay = lines[(1, "Amsterdam")]
ax.annotate("", xy=(10.9, np.interp(10.9, kx, ky)), xytext=(10.9, np.interp(10.9, ax_, ay)), arrowprops=dict(arrowstyle="<->", lw=0.8))
ax.text(10.9, 0.5, "Sahel–Europe gap\nwidens with road heat", fontsize=7, ha="center", va="center")
axes[0].set_ylabel("Change in 10-year capacity fade\nwith midday V2H (percentage points)")
cue(axes[0], "↓ lower = V2H protects battery", "lower left")
letter(axes[0], "a"); letter(axes[1], "b", dx=-0.06); fig.tight_layout(w_pad=0.6)
fig.savefig(FIGURES / "fig5_v2h_vs_pavement_heating.png"); plt.close(fig)

# ================================================================ Figure 6: per-model heat maps
rows6 = rows
A = d[d.schedule == "commute"].groupby(["model", "city"]).d_late.mean().unstack().loc[rows6, order4]
B = d[(d.schedule == "home") & (d.a == 0.0075)].groupby(["model", "city"]).d_V2H.mean().unstack().loc[rows6, order4]
ri = {m: i for i, m in enumerate(rows6)}; nr, nc = len(rows6), len(order4); cmap = plt.get_cmap("RdBu_r")
ex_i = sorted(ri[m] for m in EXCL)
fig = plt.figure(figsize=(7.0, 7.5))
gs = fig.add_gridspec(2, 3, width_ratios=[1, 0.035, 0.42], wspace=0.05, hspace=0.36, left=0.26, right=0.995, top=0.89, bottom=0.02)
def heat(r, M, vmax, title):
    ax = fig.add_subplot(gs[r, 0]); cax = fig.add_subplot(gs[r, 1]); nax = fig.add_subplot(gs[r, 2]); nax.axis("off")
    im = ax.imshow(M.values, cmap=cmap, vmin=-vmax, vmax=vmax, aspect="auto")
    for i in range(nr):
        for j in range(nc):
            v = M.values[i, j]; s = "%.1f" % v; s = "0.0" if s == "-0.0" else s
            ax.text(j, i, s, ha="center", va="center", fontsize=7, color="white" if abs(v) > 0.55 * vmax else "black")
    ax.set_yticks(range(nr)); ax.set_yticklabels([lab[m] for m in rows6])
    for t, m in zip(ax.get_yticklabels(), rows6):
        if m in EXCL: t.set_fontweight("bold")
    ax.set_xticks(range(nc)); ax.set_xticklabels([names.get(c, c) for c in order4], rotation=40, ha="left", rotation_mode="anchor")
    ax.tick_params(axis="x", top=True, labeltop=True, bottom=False, labelbottom=False, length=0); ax.tick_params(axis="y", length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    for b in [1.5, 3.5]: ax.axhline(b, color="white", lw=2.5)
    ax.axvline(7.5, color="white", lw=2.5)
    ax.text(-0.5, -3.3, title, fontsize=9, ha="left", va="bottom")
    cb = fig.colorbar(im, cax=cax); cb.set_label("Change in 10-year fade (pp)", fontsize=7); cb.set_ticks([-vmax, -vmax / 2, 0, vmax / 2, vmax]); cb.ax.tick_params(labelsize=7)
    ax.add_patch(Rectangle((-0.5, ex_i[0] - 0.5), nc, ex_i[-1] - ex_i[0] + 1, fill=False, ec="black", lw=1.2, ls=(0, (3, 2)), zorder=5))
    return ax, nax
ax0, n0 = heat(0, A, 4, "Late charging, commuter car")
ax1, n1 = heat(1, B, 18, "Midday V2H, home car (pavement heating 7.5 K per kW/m²)")
for m in rows6:
    for j, c in enumerate(order4[8:], start=8):
        if A.loc[m, c] > 0 and (A.loc[m, order4[:8]] < 0).all():
            ax0.add_patch(Rectangle((j - 0.5, ri[m] - 0.5), 1, 1, fill=False, ec="black", lw=1.6, zorder=6))
m = "NMC_Gr_75Ah_A"; ax1.add_patch(Rectangle((-0.5, ri[m] - 0.5), 3, 1, fill=False, ec="black", lw=1.6, zorder=6))
def note(nax, ax, yrow, text, dash=False):
    yv = ax.transData.transform((0, yrow))[1]; yn = nax.transAxes.inverted().transform((0, yv))[1]
    nax.plot([0.40, 0.50], [yn, yn], color="black", lw=1.2, ls=(0, (3, 2)) if dash else "-", transform=nax.transAxes, clip_on=False)
    nax.text(0.54, yn, text, fontsize=7, va="center", ha="left", transform=nax.transAxes, fontweight="bold")
fig.canvas.draw()
for ax, nax in [(ax0, n0), (ax1, n1)]: note(nax, ax, ex_i[0] + 0.5, "Left out in\n10-model\nchecks", dash=True)
note(n0, ax0, 10, "Helps in all\nWest African\ncities, harms\nin Europe")
note(n1, ax1, ri["NMC_Gr_75Ah_A"], "Helps only\nin the Sahel")
fig.text(0.01, 0.985, "a", fontsize=10, fontweight="bold", va="top"); fig.text(0.01, 0.485, "b", fontsize=10, fontweight="bold", va="top")
fig.savefig(FIGURES / "fig6_per_model_heatmaps.png"); plt.close(fig)

# ================================================================ Figure S1: storage fade vs SOC
dfS = pd.read_csv(RESULTS / "model_check_storage_soc_curves_fine.csv")
mods = [("Nmc811_GrSi_LGM50_5Ah_Battery", "LG M50 (NMC811, Gr-Si)"), ("NCA_GrSi_SonyMurata2p5Ah_Battery", "Sony-Murata NCA (Gr-Si)"),
        ("Nmc622_Gr_DENSO50Ah_Battery", "DENSO NMC622"), ("NMC_Gr_50Ah_B1", "NMC 50 Ah B1 (reference)")]
Tc = {20: "#fdae6b", 27: "#e6550d", 35: "#7f2704"}; Tm = {20: "o", 27: "s", 35: "^"}
fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.6))
for ax, (m, t), L in zip(axes, mods, "abcd"):
    s = dfS[dfS.model == m]
    for T in (20, 27, 35):
        q = s[s["T"] == T].sort_values("soc"); ax.plot(q.soc * 100, q.fade, color=Tc[T], marker=Tm[T], ms=4, lw=1.4, label=f"{T} °C")
    ax.axvspan(70, 90, color="#e0e0e0", alpha=0.5, lw=0, zorder=0)
    ax.set_title(t, fontsize=8); ax.set_xticks([50, 70, 90]); ax.margins(y=0.08); letter(ax, L, dx=-0.25)
    ax.set_xlabel("Storage SOC (%)")
axes[0].set_ylabel("10-year storage fade (%)")
axes[3].legend(loc="upper left", fontsize=7, handletextpad=0.3, borderaxespad=0.2)
axes[0].text(80, axes[0].get_ylim()[0] + 0.3, "range set by\nlate charging", fontsize=7, ha="center", va="bottom", color=GREY)
fig.tight_layout(w_pad=0.9); fig.savefig(FIGURES / "figS1_storage_fade_vs_soc.png"); plt.close(fig)
print("figures written to", FIGURES)
