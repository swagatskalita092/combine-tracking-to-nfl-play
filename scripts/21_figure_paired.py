# Figure 3 (replaces the prior-weight figure). Circles: the seven main outcomes, intervals from the full-refit player bootstrap (22_refit_bootstrap.py).
# Squares: alignment rows, intervals from the full-refit bootstrap with cross-fitted alignment means (23_refit_bootstrap_alignment.py).
# (original header follows)
# Figure 3 (replaces the prior-weight figure): paired differences between priors at k = 0, as % of the position-average error.
# Reads weight_only_comparison.csv (script 19) and dl_role_split.csv (script 20). Filled marker = 95% CI excludes zero.
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = sys.argv[1]
BLUE="#257de0"; INK="#191919"; INK2="#666666"; GRID="#e7e7e7"; AXIS="#c2c2c2"
plt.rcParams.update({"font.family":["Lato","DejaVu Sans"],"font.size":10,"axes.edgecolor":AXIS,"axes.labelcolor":INK2,"xtick.color":INK2,"ytick.color":INK,
 "axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.color":GRID,"grid.linewidth":1,"axes.axisbelow":True,"figure.facecolor":"white","axes.facecolor":"white","text.color":INK})
W = pd.read_csv(f"{O}/weight_only_comparison.csv"); W = W[W.k == 0].set_index("outcome")
RF = pd.read_csv(f"{O}/refit_bootstrap.csv"); RF = RF[RF.k == 0].set_index(["outcome", "comparison"])   # full-refit player bootstrap (script 22)
S = pd.read_csv(f"{O}/dl_role_split.csv"); S = S[S.k == 0].set_index("variant")
SW = pd.read_csv(f"{O}/wr_role_split.csv"); SW = SW[SW.k == 0].set_index("variant")
RA = pd.read_csv(f"{O}/refit_bootstrap_alignment.csv"); RA = RA[RA.k == 0].set_index(["pos", "variant", "comparison"])   # script 23
rows = [("DL top speed", W.loc["DL in-game top speed"], "DL in-game top speed"), ("DL top speed, alignment-adjusted", S.loc["adj_all"], ("DL", "adj_all")), ("DL top speed, EDGE plays only", S.loc["edge"], ("DL", "edge")), ("DL top speed, INTERIOR plays only", S.loc["interior"], ("DL", "interior")),
        ("DL top speed, game-centered", S.loc["game_adj"], ("DL", "game_adj")), ("WR top speed", W.loc["WR in-game top speed"], "WR in-game top speed"), ("WR top speed, alignment-adjusted", SW.loc["adj_all"], ("WR", "adj_all")), ("WR top speed, game-centered", SW.loc["game_adj"], ("WR", "game_adj")), ("WR separation", W.loc["WR adjusted separation"], "WR adjusted separation"), ("DL get-off", W.loc["DL get-off (lower=faster)"], "DL get-off (lower=faster)"),
        ("DB top speed", W.loc["DB in-game top speed"], "DB in-game top speed"), ("OL top speed", W.loc["OL in-game top speed"], "OL in-game top speed"), ("OL pressure allowed", W.loc["OL pressure allowed"], "OL pressure allowed")]
panels = [("wt_vs_pos", "A. Weight-only prior\nvs position average"), ("off_vs_wt", "B. Official 40 / 10-yd + weight\nvs weight-only"), ("sens_vs_wt", "C. Tracked speed + weight\nvs weight-only")]
fig, axs = plt.subplots(1, 3, figsize=(12.5, 6.1), sharey=True); y = np.arange(len(rows))[::-1]
for ax, (key, title) in zip(axs, panels):
    for yi, (lab, r, ro) in zip(y, rows):
        s = 100 / r.mse_pos; g = r[f"gain_{key}"] * s
        lo, hi = (RA.loc[(*ro, key), "lo"] * s, RA.loc[(*ro, key), "hi"] * s) if isinstance(ro, tuple) else (RF.loc[(ro, key), "lo"] * s, RF.loc[(ro, key), "hi"] * s); sig = lo > 0 or hi < 0
        ax.plot([lo, hi], [yi, yi], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(g, yi, "s" if isinstance(ro, tuple) else "o", color=BLUE if sig else "white", markeredgecolor=BLUE, markeredgewidth=2, markersize=8, zorder=3)
    ax.axvline(0, color=INK2, lw=1, zorder=1); ax.set_title(title, fontsize=10.5, loc="left", color=INK, fontweight="semibold"); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Change in held-out error, % of position-average error\n(positive = lower error)", fontsize=9)
axs[0].set_yticks(y); axs[0].set_yticklabels([r[0] for r in rows]); axs[0].set_xlim(-30, 90); axs[1].set_xlim(-45, 45); axs[2].set_xlim(-45, 60)
for ax in axs: ax.set_ylim(-0.7, len(rows) - 0.3)
fig.suptitle("Figure 3. Weight carries most of the gain; timing and tracking rarely add detectably (k = 0, 95% bootstrap CI)", x=0.02, ha="left", fontsize=11.5, fontweight="semibold", y=0.985)
fig.text(0.02, 0.01, "Circles: full-refit player bootstrap (300 resamples). Squares: same bootstrap with alignment means or game benchmarks re-estimated each time. Filled: interval excludes zero\n(in B and C, left of zero = detectably worse); open: includes zero. Alignment rows score each play against its alignment's mean (other players only); game-centered rows\nsubtract the mean of the other tracked same-position players in the game (training players only).", fontsize=8.5, color=INK2)
fig.tight_layout(rect=(0, 0.08, 1, 0.94)); fig.savefig(f"{O}/figures/fig3_paired_vs_weight.png", dpi=200); plt.close(fig)
print("saved fig3_paired_vs_weight.png")
