# Player-level bootstrap WITH full refit (added after review: the fixed-error bootstrap ignores refit uncertainty).
# Each replicate resamples the player pool with replacement (all copies of a player stay together), refits the prior and variance components
# for every held-out player on the OTHER resampled players (copies of the held-out player are excluded, so there is no leakage), scores the
# held-out players weighted by their multiplicity, and records the paired gains. Percentile intervals over replicates.
# Outcomes: the seven Table 2 outcomes, k = 0 and 25. Same arms and cohort as 19_weight_only_comparison.py. Output: refit_bootstrap.csv
# Replicate b of outcome j draws from its own generator default_rng([seed, j, b]), so running replicates in chunks and pooling them gives exactly the same result as one run.
# IDENT=1 in the environment replaces the resample by the pool itself (identity check against 19_weight_only_comparison.py).
# usage: python 22_refit_bootstrap.py DATA OUT [B=300] [seed=2027] [tag=] [start=0] [stop=B]   (tag != '' writes only the raw replicate values of replicates start..stop-1, to be pooled)
import sys, os, io, contextlib, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
D, O = sys.argv[1], sys.argv[2]; B = int(sys.argv[3]) if len(sys.argv) > 3 else 300; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 2027; TAG = sys.argv[5] if len(sys.argv) > 5 else ""
START = int(sys.argv[6]) if len(sys.argv) > 6 else 0; STOP = int(sys.argv[7]) if len(sys.argv) > 7 else B
SRC = globals().get("SRC12") or open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "12_snaps_equivalent.py")).read()
ns = {}; sys.argv = ["x", D, O]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC.split("out=[]")[0], "12_setup", "exec"), ns)
cr = pd.read_csv(f"{D}/combine_results.csv", na_values=["NA"]).set_index("nfl_id")
f = pd.read_csv(f"{O}/forty_run_features.csv").groupby("nfl_id")[["maint", "peak_acc", "d95", "vmax", "v10"]].mean()
T = cr[["forty", "ten_yd_split", "combine_weight", "combine_position"]].join(f); ns["T"] = T
tabs, fit_prior, predict, KS, LATE = (ns[k] for k in ("tabs", "fit_prior", "predict", "KS", "LATE"))
OFF = ["forty", "ten_yd_split", "combine_weight"]; SENS = ["vmax", "v10", "combine_weight"]; WT = ["combine_weight"]
ARMS = (("pos", []), ("wt", WT), ("off", OFF), ("sens", SENS)); K2 = [k for k in KS if k in (0, 25)]
rows = []; raw = []
import collections; FL = collections.defaultdict(list)
for oj, (name, (P, df)) in enumerate(tabs.items()):
    df = df.sort_values(["nfl_id", "game_id", "play_id"])
    ok = T[T.combine_position == P].dropna(subset=OFF + SENS + ["maint", "peak_acc", "d95"]).index
    df = df[df.nfl_id.isin(ok)]; g = df.groupby("nfl_id").y
    st = pd.DataFrame({"n": g.size(), "mean": g.mean(), "var": g.var(ddof=1)})
    pool = np.array(st[st.n >= 30].index.tolist()); testset = set(st[st.n >= KS[-1] + LATE].index.tolist())
    if len(testset) < 15: continue
    ys = {i: df[df.nfl_id == i].y.values for i in testset}
    reps = []
    for b in range(START, STOP):
        draw = pool.copy() if os.environ.get("IDENT") else np.random.default_rng([SEED, oj, b]).choice(pool, size=len(pool), replace=True); ids, cnt = np.unique(draw, return_counts=True); mult = dict(zip(ids, cnt))
        held = [i for i in ids if i in testset]
        if len(held) < 10: continue
        err = {k: {a: [] for a, _ in ARMS} for k in K2}; wts = []
        for pid in held:
            train = [i for i in ids if i != pid for _ in range(mult[i])]; rs = st.loc[train]
            sig2 = ((rs.n - 1) * rs["var"]).sum() / (rs.n - 1).sum(); tpos = fit_prior(train, st, [], sig2)[3]; pri = {}
            for a, cols in ARMS:
                bb, mu, sd, t2 = fit_prior(train, st, cols, sig2)
                if a != "pos": FL[(name, a)].append(t2 < 0.02 * tpos); t2 = max(t2, 0.02 * tpos)   # floor-binding log
                pri[a] = (predict(bb, mu, sd, pid, cols), t2)
            y = ys[pid]; late = y[-LATE:].mean(); wts.append(mult[pid])
            for k in K2:
                for a, _ in ARMS:
                    m0, t2 = pri[a]; post = m0 if k == 0 else (k / sig2 * y[:k].mean() + m0 / t2) / (k / sig2 + 1 / t2); err[k][a].append((post - late) ** 2)
        w = np.array(wts, float); w /= w.sum(); rec = {}
        for k in K2:
            e = {a: np.array(v) for a, v in err[k].items()}
            for lab, d in (("wt_vs_pos", e["pos"] - e["wt"]), ("off_vs_pos", e["pos"] - e["off"]), ("off_vs_wt", e["wt"] - e["off"]), ("sens_vs_wt", e["wt"] - e["sens"])): rec[(k, lab)] = float((w * d).sum())
        reps.append(rec)
    for k in K2:
        for lab in ("wt_vs_pos", "off_vs_pos", "off_vs_wt", "sens_vs_wt"):
            v = np.array([r[(k, lab)] for r in reps]); raw += [dict(outcome=name, k=k, comparison=lab, value=x) for x in v]; rows.append(dict(outcome=name, k=k, comparison=lab, B=len(reps), boot_mean=v.mean(), lo=np.percentile(v, 2.5), hi=np.percentile(v, 97.5)))
    print(f"[{name}] done, {len(reps)} replicates; variance floor binds in " + ", ".join(f"{a} {np.mean(FL[(name, a)]):.0%}" for a in ("wt", "off", "sens")), flush=True)
if TAG: pd.DataFrame(raw).to_csv(f"{O}/refit_reps_{TAG}.csv", index=False)
else: pd.DataFrame(rows).to_csv(f"{O}/refit_bootstrap.csv", index=False)
