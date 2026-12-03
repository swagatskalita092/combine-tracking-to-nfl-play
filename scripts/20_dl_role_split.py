# Role (alignment) split with cross-fitted alignment means. Added after review.
# Question: does a Combine prior's gain survive once each play's top speed is measured against the mean of its alignment?
#   DL: EDGE vs INTERIOR_LINE.  WR: WR vs SLOT_WR.  (lined_up_position in player_play)
# Every play is kept (other alignments such as OLB or TE get their own means), so raw_all equals the main analysis (Table 2).
# Variants: raw_all (no adjustment, same players), adj_all (adjusted), by-alignment subsets, adj_pass (DL, plays with a recorded pass_result).
# CROSS-FITTING: for every held-out player the alignment means are recomputed from the OTHER players' plays only, and both the training
# players' statistics and the held-out player's early/late plays are re-expressed against those means (no outcome of the test player enters the adjustment).
# Same LOO machinery and arms as 19_weight_only_comparison.py. Outputs: dl_role_split.csv, wr_role_split.csv (suffix _relaxed with argv[3] = "relaxed").
import sys, os, io, contextlib, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
D, O = sys.argv[1], sys.argv[2]
RELAXED = len(sys.argv) > 3 and sys.argv[3] == "relaxed"
SRC = globals().get("SRC12") or open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "12_snaps_equivalent.py")).read()
ns = {}; sys.argv = ["x", D, O]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC.split("out=[]")[0], "12_setup", "exec"), ns)
cr = pd.read_csv(f"{D}/combine_results.csv", na_values=["NA"]).set_index("nfl_id")
f = pd.read_csv(f"{O}/forty_run_features.csv").groupby("nfl_id")[["maint", "peak_acc", "d95", "vmax", "v10"]].mean()
T = cr[["forty", "ten_yd_split", "combine_weight", "combine_position"]].join(f); ns["T"] = T
fit_prior, predict, KS, LATE = (ns[k] for k in ("fit_prior", "predict", "KS", "LATE"))
OFF = ["forty", "ten_yd_split", "combine_weight"]; SENS = ["vmax", "v10", "combine_weight"]; WT = ["combine_weight"]
REQ = OFF + SENS + ([] if RELAXED else ["maint", "peak_acc", "d95"])
ARMS = (("pos", []), ("wt", WT), ("off", OFF), ("sens", SENS))
games = pd.read_csv(f"{D}/games.csv")
pp = pd.read_csv(f"{D}/player_play.csv", low_memory=False, usecols=["game_id", "play_id", "nfl_id", "lined_up_position", "pass_result"]).merge(games[["game_id", "season_type"]], on="game_id")
pp = pp[pp.season_type == "REG"]
sp0 = pd.read_csv(f"{O}/ingame_speed_play.csv"); sp0 = sp0[sp0.n >= 20].copy(); sp0["pos"] = sp0.nfl_id.map(cr.combine_position)
rng = np.random.default_rng(2027)
def ci(d, B=4000):
    n = len(d); bs = np.array([d[rng.integers(0, n, n)].mean() for _ in range(B)]); return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)

def run(pos, aligns, variants_spec):
    df0 = sp0[sp0.pos == pos].merge(pp[["game_id", "play_id", "nfl_id", "lined_up_position", "pass_result"]], on=["game_id", "play_id", "nfl_id"], how="left")
    df0["lined_up_position"] = df0.lined_up_position.fillna("UNKNOWN"); df0["is_pass"] = df0.pass_result.notna()   # every play is kept; each alignment value gets its own mean, so the cohort equals the main analysis
    ok = T[T.combine_position == pos].dropna(subset=REQ).index; df0 = df0[df0.nfl_id.isin(ok)].sort_values(["nfl_id", "game_id", "play_id"])
    print(f"\n##### {pos}: plays by alignment", df0.lined_up_position.value_counts().to_dict(), "| mean peak speed:", df0.groupby("lined_up_position").smax.mean().round(2).to_dict())
    rows = []
    for name, (sel, adjust) in variants_spec.items():
        df = df0[sel(df0)].copy()
        if name == "game_adj":   # shared-game sensitivity, leave-own-out: each play minus the mean of the OTHER tracked same-position players' plays in its game (the earlier version included the player's own plays, which removed part of his own signal)
            allp = sp0[sp0.pos == pos]; gs = allp.groupby("game_id").smax.agg(["sum", "size"]); ps = allp.groupby(["game_id", "nfl_id"]).smax.agg(["sum", "size"]).rename(columns={"sum": "ps", "size": "pn"})
            x = df.join(gs, on="game_id").join(ps, on=["game_id", "nfl_id"]); on = x["size"] - x.pn; bench = np.where(on > 0, (x["sum"] - x.ps) / np.maximum(on, 1), allp.smax.mean())
            print(f"   game_adj: plays with no other tracked player in the game (fallback to overall mean): {(on == 0).mean():.1%}"); df["smax"] = df.smax.values - bench
        g = df.groupby("nfl_id").smax
        st0 = pd.DataFrame({"n": g.size(), "mean": g.mean(), "var": g.var(ddof=1)})
        pool = st0[st0.n >= 30].index.tolist(); test = st0[st0.n >= KS[-1] + LATE].index.tolist()
        print(f"[{name}] pool {len(pool)}, test {len(test)}")
        if len(test) < 15: print("   too few test players; not scored"); continue
        df["a"] = df.lined_up_position; df["sq"] = df.smax ** 2
        Pt = df.groupby(["nfl_id", "a"]).agg(n=("smax", "size"), s=("smax", "sum"), q=("sq", "sum")).reset_index()
        plays = {i: (d.smax.values, d.a.values) for i, d in df[df.nfl_id.isin(test)].groupby("nfl_id", sort=False)}
        def fold_stats(rest):
            if not adjust: return st0, None
            R = Pt[Pt.nfl_id.isin(rest)].groupby("a")[["n", "s"]].sum(); am = (R.s / R.n).to_dict(); overall = R.s.sum() / R.n.sum()   # an alignment unseen in training falls back to the overall training mean
            am = {a: am.get(a, overall) for a in Pt.a.unique()}
            m = Pt.a.map(am); X = Pt.assign(adj_s=Pt.s - Pt.n * m, adj_q=Pt.q - 2 * m * Pt.s + Pt.n * m ** 2).groupby("nfl_id")[["n", "adj_s", "adj_q"]].sum()
            mean = X.adj_s / X.n; var = (X.adj_q - X.n * mean ** 2) / (X.n - 1); return pd.DataFrame({"n": X.n, "mean": mean, "var": var}), am
        E = {k: {a: [] for a, _ in ARMS} for k in KS}
        for pid in test:
            rest = [i for i in pool if i != pid]; st, am = fold_stats(rest)
            x, al = plays[pid]; y = x - np.array([am[a] for a in al]) if adjust else x
            rs = st.loc[rest]; sig2 = ((rs.n - 1) * rs["var"]).sum() / (rs.n - 1).sum(); tpos = fit_prior(rest, st, [], sig2)[3]; pri = {}
            for a, cols in ARMS:
                b, mu, sd, t2 = fit_prior(rest, st, cols, sig2)
                if a != "pos": t2 = max(t2, 0.02 * tpos)
                pri[a] = (predict(b, mu, sd, pid, cols), t2)
            late = y[-LATE:].mean()
            for k in KS:
                for a, _ in ARMS:
                    m0, t2 = pri[a]; post = m0 if k == 0 else (k / sig2 * y[:k].mean() + m0 / t2) / (k / sig2 + 1 / t2); E[k][a].append((post - late) ** 2)
        for k in KS:
            e = {a: np.array(v) for a, v in E[k].items()}
            r = dict(pos=pos, variant=name, k=k, n_pool=len(pool), n_test=len(test), mse_pos=e["pos"].mean(), mse_wt=e["wt"].mean(), mse_off=e["off"].mean(), mse_sens=e["sens"].mean())
            for lab, d in (("wt_vs_pos", e["pos"] - e["wt"]), ("off_vs_pos", e["pos"] - e["off"]), ("sens_vs_pos", e["pos"] - e["sens"]), ("off_vs_wt", e["wt"] - e["off"]), ("sens_vs_wt", e["wt"] - e["sens"])):
                m, lo, hi = ci(d); r[f"gain_{lab}"] = m; r[f"lo_{lab}"] = lo; r[f"hi_{lab}"] = hi
            rows.append(r)
    return pd.DataFrame(rows)

def show(R):
    for k in (0, 25):
        print(f"\n--- k = {k}  (gain = reduction in held-out squared error; positive = better)")
        for _, r in R[R.k == k].iterrows():
            print(f"{r.variant:9s} n={int(r.n_test):3d} | MSE pos {r.mse_pos:.4f} wt {r.mse_wt:.4f} off {r.mse_off:.4f} sens {r.mse_sens:.4f} | wt-vs-pos {r.gain_wt_vs_pos:+.4f} [{r.lo_wt_vs_pos:+.4f},{r.hi_wt_vs_pos:+.4f}] | off-vs-pos {r.gain_off_vs_pos:+.4f} [{r.lo_off_vs_pos:+.4f},{r.hi_off_vs_pos:+.4f}] | off-vs-wt {r.gain_off_vs_wt:+.4f} [{r.lo_off_vs_wt:+.4f},{r.hi_off_vs_wt:+.4f}] | sens-vs-wt {r.gain_sens_vs_wt:+.4f} [{r.lo_sens_vs_wt:+.4f},{r.hi_sens_vs_wt:+.4f}]")
suf = "_relaxed" if RELAXED else ""
dlv = {"raw_all": (lambda d: d.smax.notna(), False), "adj_all": (lambda d: d.smax.notna(), True), "edge": (lambda d: d.lined_up_position == "EDGE", False),
       "interior": (lambda d: d.lined_up_position == "INTERIOR_LINE", False), "adj_pass": (lambda d: d.is_pass, True), "game_adj": (lambda d: d.smax.notna(), False)}
R = run("DL", ["EDGE", "INTERIOR_LINE"], dlv); R.to_csv(f"{O}/dl_role_split{suf}.csv", index=False); show(R)
wrv = {"raw_all": (lambda d: d.smax.notna(), False), "adj_all": (lambda d: d.smax.notna(), True), "outside": (lambda d: d.lined_up_position == "WR", False), "slot": (lambda d: d.lined_up_position == "SLOT_WR", False), "game_adj": (lambda d: d.smax.notna(), False)}
R2 = run("WR", ["WR", "SLOT_WR"], wrv); R2.to_csv(f"{O}/wr_role_split{suf}.csv", index=False); show(R2)
