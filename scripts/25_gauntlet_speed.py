# Gauntlet drill (WR, DB): does tracked peak speed in the football-specific drill relate to in-game top speed beyond size, the 40, and tracked 40 speed?
# Usage: python 25_gauntlet_speed.py DATA OUT     Output: gauntlet_speed.csv
import sys, numpy as np, pandas as pd, warnings
rankdata = lambda a: pd.Series(a).rank().values
warnings.filterwarnings("ignore")
D, O = sys.argv[1], sys.argv[2]; rng = np.random.default_rng(2027)
cr = pd.read_csv(f"{D}/combine_results.csv", na_values=["NA"]).set_index("nfl_id")
f = pd.read_csv(f"{O}/forty_run_features.csv").groupby("nfl_id").vmax.mean()
ct = pd.read_csv(f"{D}/combine_tracking.csv", usecols=["nfl_id", "drill_name", "attempt", "time", "s"])
g = ct[ct.drill_name == "GAUNTLET_DRILL"].sort_values(["nfl_id", "attempt", "time"])
g["sm"] = g.groupby(["nfl_id", "attempt"]).s.transform(lambda x: x.rolling(5, center=True, min_periods=3).median())  # 0.5 s median filter vs spikes
gp = g.groupby(["nfl_id", "attempt"]).sm.max().groupby("nfl_id").mean().rename("gaunt")
sp = pd.read_csv(f"{O}/ingame_speed_play.csv").groupby("nfl_id").smax.agg(["mean", "size"]).rename(columns={"mean": "game_top", "size": "n"})
S = cr[["combine_position", "combine_height", "combine_weight", "forty"]].join(gp, how="inner").join(f, how="left").join(sp, how="inner"); S = S[S.n >= 100]
def resid(y, X):
    X = np.column_stack([np.ones(len(y)), X]); return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
def pr(x, y, Z):
    rx, ry = rankdata(x), rankdata(y); Zr = np.column_stack([rankdata(z) for z in Z.T])
    return np.corrcoef(resid(rx, Zr), resid(ry, Zr))[0, 1]
rows = []
for pos in ["WR", "DB"]:
    q = S[S.combine_position == pos].dropna(subset=["gaunt", "forty", "vmax", "combine_weight", "combine_height", "game_top"])
    size = q[["combine_weight", "combine_height"]].values
    specs = {"gauntlet peak speed | size": (q.gaunt.values, size), "official 40 (flipped) | size": (-q.forty.values, size), "tracked 40 top speed | size": (q.vmax.values, size),
             "gauntlet | size + official 40": (q.gaunt.values, np.column_stack([size, q.forty.values])), "gauntlet | size + tracked 40 top speed": (q.gaunt.values, np.column_stack([size, q.vmax.values]))}
    for lab, (x, Z) in specs.items():
        est = pr(x, q.game_top.values, Z); idx = np.arange(len(q))
        bs = []
        for _ in range(2000):
            b = rng.choice(idx, len(idx)); bs.append(pr(x[b], q.game_top.values[b], Z[b]))
        rows.append(dict(position=pos, measure=lab, n=len(q), rho=est, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)))
R = pd.DataFrame(rows); R.to_csv(f"{O}/gauntlet_speed.csv", index=False)
print(R.round(2).to_string(index=False))
print(S.groupby("combine_position").gaunt.describe().loc[["WR","DB"]].round(2))
