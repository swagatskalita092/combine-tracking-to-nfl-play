# Paired comparison of priors against the WEIGHT-ONLY prior (added after review: "what do tracking/timing numbers add beyond body size?")
# Same leave-one-player-out machinery as 12_snaps_equivalent.py, same players in every arm.
# Arms: position average | weight only | official 40 + 10-yd split + weight | tracked top speed + 10-yd speed + weight.
# gain_X_vs_wt = MSE(weight-only) - MSE(X); positive = X better than weight-only. Output: weight_only_comparison.csv
import sys, os, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
D, O = sys.argv[1], sys.argv[2]
RELAXED = len(sys.argv) > 3 and sys.argv[3] == "relaxed"   # sensitivity: do not require the (unused here) shape features to be present
SRC = globals().get("SRC12") or open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "12_snaps_equivalent.py")).read()
ns = {}; sys.argv = ["x", D, O]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC.split("out=[]")[0], "12_setup", "exec"), ns)
cr = pd.read_csv(f"{D}/combine_results.csv", na_values=["NA"]).set_index("nfl_id")
f = pd.read_csv(f"{O}/forty_run_features.csv").groupby("nfl_id")[["maint", "peak_acc", "d95", "vmax", "v10"]].mean()
T = cr[["forty", "ten_yd_split", "combine_weight", "combine_position"]].join(f); ns["T"] = T      # fit_prior/predict read T from ns
tabs, fit_prior, predict, KS, LATE = (ns[k] for k in ("tabs", "fit_prior", "predict", "KS", "LATE"))
OFF = ["forty", "ten_yd_split", "combine_weight"]; SENS = ["vmax", "v10", "combine_weight"]; WT = ["combine_weight"]
ARMS = (("pos", []), ("wt", WT), ("off", OFF), ("sens", SENS))
rng = np.random.default_rng(2027); rows = []
def ci(d, B=4000):
    n = len(d); bs = np.array([d[rng.integers(0, n, n)].mean() for _ in range(B)]); return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)
for name, (P, df) in tabs.items():
    df = df.sort_values(["nfl_id", "game_id", "play_id"])
    ok = T[T.combine_position == P].dropna(subset=OFF + SENS + ([] if RELAXED else ["maint", "peak_acc", "d95"])).index
    df = df[df.nfl_id.isin(ok)]; g = df.groupby("nfl_id").y
    st = pd.DataFrame({"n": g.size(), "mean": g.mean(), "var": g.var(ddof=1)})
    pool = st[st.n >= 30].index.tolist(); test = st[st.n >= KS[-1] + LATE].index.tolist()
    if len(test) < 15: continue
    ys = {i: df[df.nfl_id == i].y.values for i in test}
    E = {k: {a: [] for a, _ in ARMS} for k in KS}
    for pid in test:
        rest = [i for i in pool if i != pid]; rs = st.loc[rest]; sig2 = ((rs.n - 1) * rs["var"]).sum() / (rs.n - 1).sum()
        tpos = fit_prior(rest, st, [], sig2)[3]; pri = {}
        for a, cols in ARMS:
            b, mu, sd, t2 = fit_prior(rest, st, cols, sig2)
            if a != "pos": t2 = max(t2, 0.02 * tpos)
            pri[a] = (predict(b, mu, sd, pid, cols), t2)
        y = ys[pid]; late = y[-LATE:].mean()
        for k in KS:
            for a, _ in ARMS:
                m0, t2 = pri[a]; post = m0 if k == 0 else (k / sig2 * y[:k].mean() + m0 / t2) / (k / sig2 + 1 / t2); E[k][a].append((post - late) ** 2)
    for k in KS:
        e = {a: np.array(v) for a, v in E[k].items()}
        r = dict(outcome=name, k=k, n_test=len(test), mse_pos=e["pos"].mean(), mse_wt=e["wt"].mean(), mse_off=e["off"].mean(), mse_sens=e["sens"].mean())
        for lab, d in (("wt_vs_pos", e["pos"] - e["wt"]), ("off_vs_wt", e["wt"] - e["off"]), ("sens_vs_wt", e["wt"] - e["sens"]), ("sens_vs_off", e["off"] - e["sens"])):
            m, lo, hi = ci(d); r[f"gain_{lab}"] = m; r[f"lo_{lab}"] = lo; r[f"hi_{lab}"] = hi
        rows.append(r)
R = pd.DataFrame(rows); R.to_csv(f"{O}/weight_only_comparison{'_relaxed' if RELAXED else ''}.csv", index=False)
pd.set_option("display.width", 250); print("MSE by prior (lower better), and gains vs WEIGHT-ONLY (positive = better than weight only), 95% CI")
for k in (0, 25):
    print(f"\n--- k = {k}")
    for _, r in R[R.k == k].iterrows():
        print(f"{r.outcome:28s} n={int(r.n_test):3d} | MSE pos {r.mse_pos:.4f} wt {r.mse_wt:.4f} off {r.mse_off:.4f} sens {r.mse_sens:.4f} | wt-vs-pos {r.gain_wt_vs_pos:+.4f} [{r.lo_wt_vs_pos:+.4f},{r.hi_wt_vs_pos:+.4f}] | off-vs-wt {r.gain_off_vs_wt:+.4f} [{r.lo_off_vs_wt:+.4f},{r.hi_off_vs_wt:+.4f}] | sens-vs-wt {r.gain_sens_vs_wt:+.4f} [{r.lo_sens_vs_wt:+.4f},{r.hi_sens_vs_wt:+.4f}]")
