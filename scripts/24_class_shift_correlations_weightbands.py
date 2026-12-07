# Added after a review of public competitor notebooks (7 Dec 2026). Four small checks, all from files already produced by scripts 08/09:
#  A. class shift: do tracked 40-yard-dash features differ by draft class within position? (2025 clips were exported differently, per several public notebooks)
#  B. Test 1 repeated with shape features standardized within position x draft class (otherwise identical to script 10)
#  C. size-adjusted rank correlation of tracked top speed (and official 40) with in-game top speed, by position (player bootstrap)
#  D. weight-band example for defensive linemen: in-game top speed by weight band, and what a faster-than-band-median official 40 adds
# Usage: python 24_class_shift_correlations_weightbands.py DATA OUT      Outputs: class_shift.csv, translation_results_withinclass.csv, speed_correlations.csv, dl_weight_bands.csv
import sys, os, io, contextlib, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
D, O = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(2027)
cr = pd.read_csv(f"{D}/combine_results.csv", na_values=["NA"]).set_index("nfl_id")
f = pd.read_csv(f"{O}/forty_run_features.csv").groupby("nfl_id")[["vmax", "peak_acc", "v10", "maint", "d95"]].mean()
P = cr[["draft_year", "combine_position", "combine_height", "combine_weight", "forty"]].join(f, how="inner")
pd.set_option("display.width", 220)

# ---------------- A. class shift
print("A. Tracked 40-yard-dash features by draft class (player means; effect = 2025 minus mean of 2023-24, in SD of the position's players, 95% player-bootstrap CI)")
rows = []
for pos in ["DL", "WR", "DB", "OL", "TE"]:
    q = P[P.combine_position == pos]
    for feat in ["vmax", "peak_acc"]:
        sd = q[feat].std(); a = q[q.draft_year == 2025][feat].values; b = q[q.draft_year != 2025][feat].values
        bs = [(rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean()) / sd for _ in range(2000)]
        r = dict(position=pos, feature=feat, n=len(q), mean_2023=q[q.draft_year == 2023][feat].mean(), mean_2024=q[q.draft_year == 2024][feat].mean(), mean_2025=a.mean(),
                 effect_sd=(a.mean() - b.mean()) / sd, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)); rows.append(r)
CS = pd.DataFrame(rows); CS.to_csv(f"{O}/class_shift.csv", index=False)
for _, r in CS.iterrows():
    print(f"  {r.position:3s} {r.feature:9s} n={int(r.n):3d} | 2023 {r.mean_2023:6.2f} 2024 {r.mean_2024:6.2f} 2025 {r.mean_2025:6.2f} | 2025 vs earlier {r.effect_sd:+.2f} SD [{r.lo:+.2f},{r.hi:+.2f}]")

# ---------------- B. Test 1 with shape features standardized within position x draft class
SRC10 = globals().get("SRC10") or open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "10_translation_test.py")).read()
anchor = "print(\"players with baseline"
assert anchor in SRC10
patch = ("T[FEAT] = T[FEAT].groupby([T.combine_position, cr.loc[T.index, 'draft_year']]).transform(lambda s: (s - s.mean()) / s.std())\n")
src = SRC10.replace(anchor, patch + anchor, 1).replace("translation_results.csv", "translation_results_withinclass.csv")
ns = {}; argv0 = sys.argv; sys.argv = ["x", D, O]
buf = io.StringIO()
with contextlib.redirect_stdout(buf): exec(compile(src, "10_withinclass", "exec"), ns)
sys.argv = argv0
print("\nB. Test 1 repeated with the three shape features standardized within position x draft class (everything else as in the original Test 1)")
R = pd.read_csv(f"{O}/translation_results_withinclass.csv")
orig = f"{O}/translation_results.csv"
O0 = pd.read_csv(orig).set_index("outcome") if os.path.exists(orig) else None
for _, r in R.iterrows():
    o = "" if O0 is None or r.outcome not in O0.index else f" | original CV gain {O0.loc[r.outcome, 'cv_gain']:+.3f}, p {O0.loc[r.outcome, 'perm_p']:.3f}"
    print(f"  {r.outcome:45s} n={int(r.n):3d} CV R2 gain {r.cv_gain:+.3f}, permutation p {r.perm_p:.3f}{o}")
print(f"  smallest permutation p across the outcomes: {R.perm_p.min():.3f}; outcomes with CV gain > 0: {(R.cv_gain > 0).sum()} of {len(R)}")

# ---------------- C. size-adjusted rank correlations with in-game top speed
sp = pd.read_csv(f"{O}/ingame_speed_play.csv").groupby("nfl_id").smax.agg(["mean", "size"]).rename(columns={"mean": "game_top", "size": "n"})
S = sp[sp.n >= 100].join(P, how="inner")
def rk(x): return pd.Series(np.asarray(x, float)).rank().values
def resid(y, X):
    A = np.c_[np.ones(len(y)), X]; return y - A @ np.linalg.lstsq(A, y, rcond=None)[0]
def pr(x, y, Z=None):
    x, y = rk(x), rk(y)
    if Z is not None: Zr = np.column_stack([rk(Z[:, j]) for j in range(Z.shape[1])]); x, y = resid(x, Zr), resid(y, Zr)
    return np.corrcoef(x, y)[0, 1]
print("\nC. Rank correlation with in-game top speed (mean per-play top speed, players with 100+ plays); adjusted = weight and height held fixed; 95% player-bootstrap CI")
rows = []
for pos in ["WR", "DL", "DB", "OL"]:
    q = S[S.combine_position == pos].dropna(subset=["vmax", "forty", "combine_weight", "combine_height", "game_top"])
    Z = q[["combine_weight", "combine_height"]].values
    for lab, x, sgn in (("tracked top speed", q.vmax.values, 1), ("official 40 time (sign flipped)", q.forty.values, -1)):
        for adj in (False, True):
            est = sgn * pr(x, q.game_top.values, Z if adj else None); bs = []
            for _ in range(2000):
                i = rng.integers(0, len(q), len(q)); bs.append(sgn * pr(x[i], q.game_top.values[i], Z[i] if adj else None))
            lo, hi = np.nanpercentile(bs, [2.5, 97.5])
            rows.append(dict(position=pos, measure=lab, adjusted=adj, n=len(q), rho=est, lo=lo, hi=hi))
            print(f"  {pos:3s} {lab:32s} {'size-adjusted' if adj else 'raw          '} n={len(q):3d} rho {est:+.2f} [{lo:+.2f},{hi:+.2f}]")
pd.DataFrame(rows).to_csv(f"{O}/speed_correlations.csv", index=False)

# ---------------- D. DL weight bands
q = S[(S.combine_position == "DL")].dropna(subset=["combine_weight", "forty", "game_top"]).copy()
games = pd.read_csv(f"{D}/games.csv")
pl = pd.read_csv(f"{D}/player_play.csv", low_memory=False, usecols=["game_id", "nfl_id", "lined_up_position"]).merge(games[["game_id", "season_type"]], on="game_id")
pl = pl[(pl.season_type == "REG") & pl.nfl_id.isin(q.index)]
q["edge_share"] = (pl.lined_up_position == "EDGE").groupby(pl.nfl_id).mean()   # share of a player's tracked plays lined up at EDGE
q["band"] = pd.cut(q.combine_weight, [0, 265, 295, 999], labels=["under 265 lb", "265-295 lb", "over 295 lb"])
print("\nD. Defensive linemen with 100+ plays: in-game top speed (yd/s, mean per-play maximum) by Combine weight band; last columns compare players with a faster vs slower official 40 than their band median")
rows = []
for b, g in q.groupby("band", observed=True):
    fast = g[g.forty <= g.forty.median()].game_top.values; slow = g[g.forty > g.forty.median()].game_top.values
    bs = [rng.choice(fast, len(fast)).mean() - rng.choice(slow, len(slow)).mean() for _ in range(4000)]
    ef, es = g[g.forty <= g.forty.median()].edge_share.mean(), g[g.forty > g.forty.median()].edge_share.mean()
    r = dict(band=str(b), n=len(g), edge_share_faster40=ef, edge_share_slower40=es, mean_top_speed=g.game_top.mean(), sd_within_band=g.game_top.std(), faster40_minus_slower40=fast.mean() - slow.mean(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)); rows.append(r)
    print(f"  {b:13s} n={len(g):2d} | mean top speed {r['mean_top_speed']:.2f} (SD within band {r['sd_within_band']:.2f}) | faster-40 half minus slower-40 half {r['faster40_minus_slower40']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] | share of plays at EDGE: faster-40 half {ef:.2f}, slower-40 half {es:.2f}")
band_means = [r["mean_top_speed"] for r in rows]
tot_sd = q.game_top.std(); print(f"  all DL: n={len(q)}, SD of top speed {tot_sd:.2f}; heaviest band mean minus lightest band mean {band_means[-1] - band_means[0]:+.2f}")
pd.DataFrame(rows).to_csv(f"{O}/dl_weight_bands.csv", index=False)
print("\nsaved class_shift.csv, translation_results_withinclass.csv, speed_correlations.csv, dl_weight_bands.csv")
