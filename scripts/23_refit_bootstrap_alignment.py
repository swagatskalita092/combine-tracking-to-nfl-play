# Player-level bootstrap WITH full refit for the alignment analyses (same logic as 22_refit_bootstrap.py, applied to script 20's variants).
# Each replicate resamples the player pool (all copies of a player stay together). For every held-out player the alignment means are
# re-estimated from the OTHER resampled players' plays (multiplicity-weighted), the prior and variance components are refit on those players
# (adjusted statistics), and the held-out player's early/late plays are re-expressed against the same means. Held-out copies are excluded.
# Variants: DL adj_all / edge / interior ; WR adj_all / outside / slot.  k = 0 and 25.
# Replicate b of variant j draws from default_rng([seed, j, b]) so chunks pool exactly.
# usage: python 23_refit_bootstrap_alignment.py DATA OUT [B=300] [seed=2027] [tag=] [start=0] [stop=B]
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
fit_prior, predict, KS, LATE = (ns[k] for k in ("fit_prior", "predict", "KS", "LATE"))
OFF = ["forty", "ten_yd_split", "combine_weight"]; SENS = ["vmax", "v10", "combine_weight"]; WT = ["combine_weight"]
REQ = OFF + SENS + ["maint", "peak_acc", "d95"]
ARMS = (("pos", []), ("wt", WT), ("off", OFF), ("sens", SENS)); K2 = [k for k in KS if k in (0, 25)]
games = pd.read_csv(f"{D}/games.csv")
pp = pd.read_csv(f"{D}/player_play.csv", low_memory=False, usecols=["game_id", "play_id", "nfl_id", "lined_up_position"]).merge(games[["game_id", "season_type"]], on="game_id")
pp = pp[pp.season_type == "REG"]
sp0 = pd.read_csv(f"{O}/ingame_speed_play.csv"); sp0 = sp0[sp0.n >= 20].copy(); sp0["pos"] = sp0.nfl_id.map(cr.combine_position)
SPEC = [("DL", "adj_all", None, True), ("DL", "edge", "EDGE", False), ("DL", "interior", "INTERIOR_LINE", False),
        ("WR", "adj_all", None, True), ("WR", "outside", "WR", False), ("WR", "slot", "SLOT_WR", False),
        ("DB", "adj_all", None, True), ("OL", "adj_all", None, True),
        ("DL", "game_adj", None, False), ("WR", "game_adj", None, False)]   # game_adj: each play minus the mean of all same-position plays in its game (shared-game sensitivity)   # DB/OL appended last so earlier variants keep their seeds
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]   # optional filter on position, e.g. ONLY=DB,OL
rows = []; raw = []
for vj, (pos, name, align_sel, adjust) in enumerate(SPEC):
    if ONLY and pos not in ONLY: continue
    if os.environ.get("ONLYV") and name != os.environ["ONLYV"]: continue   # optional filter on variant name
    df = sp0[sp0.pos == pos].merge(pp[["game_id", "play_id", "nfl_id", "lined_up_position"]], on=["game_id", "play_id", "nfl_id"], how="left")
    df["a"] = df.lined_up_position.fillna("UNKNOWN")
    ok = T[T.combine_position == pos].dropna(subset=REQ).index; df = df[df.nfl_id.isin(ok)].sort_values(["nfl_id", "game_id", "play_id"])
    if align_sel: df = df[df.a == align_sel]
    g = df.groupby("nfl_id").smax; st0 = pd.DataFrame({"n": g.size(), "mean": g.mean(), "var": g.var(ddof=1)})
    pool = np.array(st0[st0.n >= 30].index.tolist()); testset = set(st0[st0.n >= KS[-1] + LATE].index.tolist())
    if len(testset) < 15: print(f"[{pos} {name}] too few test players"); continue
    als = sorted(df.a.unique()); ai = {a: j for j, a in enumerate(als)}; pid_ix = {p: j for j, p in enumerate(pool)}
    df["sq"] = df.smax ** 2; Pt = df[df.nfl_id.isin(pool)].groupby(["nfl_id", "a"]).agg(n=("smax", "size"), s=("smax", "sum"), q=("sq", "sum")).reset_index()
    Nm = np.zeros((len(pool), len(als))); Sm = Nm.copy(); Qm = Nm.copy()
    for r in Pt.itertuples(): Nm[pid_ix[r.nfl_id], ai[r.a]] = r.n; Sm[pid_ix[r.nfl_id], ai[r.a]] = r.s; Qm[pid_ix[r.nfl_id], ai[r.a]] = r.q
    GADJ = name == "game_adj"   # shared-game sensitivity, leave-own-out and fold-internal: each play minus the mean of the OTHER training players' same-position plays in its game (no outcome of the held-out player enters; the player's own copies are excluded from his benchmark)
    if GADJ:
        gl = sorted(df.game_id.unique()); gi = {g: j for j, g in enumerate(gl)}; df["gj"] = df.game_id.map(gi)
        Pg = df[df.nfl_id.isin(pool)].groupby(["nfl_id", "gj"]).agg(n=("smax", "size"), s=("smax", "sum"), q=("sq", "sum")).reset_index()
        NG = np.zeros((len(pool), len(gl))); SG = NG.copy(); QG = NG.copy()
        for r in Pg.itertuples(): NG[pid_ix[r.nfl_id], r.gj] = r.n; SG[pid_ix[r.nfl_id], r.gj] = r.s; QG[pid_ix[r.nfl_id], r.gj] = r.q
    plays = {i: (d.smax.values, d.gj.values if GADJ else np.array([ai[a] for a in d.a.values])) for i, d in df[df.nfl_id.isin(testset)].groupby("nfl_id", sort=False)}
    reps = []
    for b in range(START, STOP):
        draw = np.random.default_rng([SEED, vj, b]).choice(pool, size=len(pool), replace=True); ids, cnt = np.unique(draw, return_counts=True); mult = dict(zip(ids, cnt))
        held = [i for i in ids if i in testset]
        if len(held) < 10: continue
        err = {k: {a: [] for a, _ in ARMS} for k in K2}; wts = []
        for pid in held:
            train = [i for i in ids if i != pid for _ in range(mult[i])]
            x, al = plays[pid]
            if GADJ:
                w = np.zeros(len(pool))
                for i in ids:
                    if i != pid: w[pid_ix[i]] = mult[i]
                Gn = w @ NG; Gs = w @ SG; overall = Gs.sum() / Gn.sum()
                on = Gn[None, :] - w[:, None] * NG; osum = Gs[None, :] - w[:, None] * SG; bench = np.where(on > 0, osum / np.maximum(on, 1e-12), overall)   # per player and game: mean of the other training players' plays
                n_ = NG.sum(1); adj_s = SG.sum(1) - (NG * bench).sum(1); adj_q = QG.sum(1) - 2 * (SG * bench).sum(1) + (NG * bench ** 2).sum(1)
                mean = adj_s / n_; var = (adj_q - n_ * mean ** 2) / (n_ - 1); st = pd.DataFrame({"n": n_, "mean": mean, "var": var}, index=pool)
                bh = np.where(Gn > 0, Gs / np.maximum(Gn, 1e-12), overall); y = x - bh[al]
            elif adjust:
                w = np.zeros(len(pool))
                for i in ids:
                    if i != pid: w[pid_ix[i]] = mult[i]
                tn = w @ Nm; ts = w @ Sm; overall = ts.sum() / tn.sum(); am = np.where(tn > 0, ts / np.maximum(tn, 1e-12), overall)
                n_ = Nm.sum(1); adj_s = Sm.sum(1) - Nm @ am; adj_q = Qm.sum(1) - 2 * Sm @ am + Nm @ (am ** 2)
                mean = adj_s / n_; var = (adj_q - n_ * mean ** 2) / (n_ - 1); st = pd.DataFrame({"n": n_, "mean": mean, "var": var}, index=pool); y = x - am[al]
            else: st = st0; y = x
            rs = st.loc[train]; sig2 = ((rs.n - 1) * rs["var"]).sum() / (rs.n - 1).sum(); tpos = fit_prior(train, st, [], sig2)[3]; pri = {}
            for a, cols in ARMS:
                bb, mu, sd, t2 = fit_prior(train, st, cols, sig2)
                if a != "pos": t2 = max(t2, 0.02 * tpos)
                pri[a] = (predict(bb, mu, sd, pid, cols), t2)
            late = y[-LATE:].mean(); wts.append(mult[pid])
            for k in K2:
                for a, _ in ARMS:
                    m0, t2 = pri[a]; post = m0 if k == 0 else (k / sig2 * y[:k].mean() + m0 / t2) / (k / sig2 + 1 / t2); err[k][a].append((post - late) ** 2)
        w_ = np.array(wts, float); w_ /= w_.sum(); rec = {}
        for k in K2:
            e = {a: np.array(v) for a, v in err[k].items()}
            for lab, d in (("wt_vs_pos", e["pos"] - e["wt"]), ("off_vs_pos", e["pos"] - e["off"]), ("off_vs_wt", e["wt"] - e["off"]), ("sens_vs_wt", e["wt"] - e["sens"])): rec[(k, lab)] = float((w_ * d).sum())
        reps.append(rec)
    for k in K2:
        for lab in ("wt_vs_pos", "off_vs_pos", "off_vs_wt", "sens_vs_wt"):
            v = np.array([r[(k, lab)] for r in reps]); raw += [dict(pos=pos, variant=name, k=k, comparison=lab, value=x) for x in v]
            rows.append(dict(pos=pos, variant=name, k=k, comparison=lab, B=len(reps), boot_mean=v.mean(), lo=np.percentile(v, 2.5), hi=np.percentile(v, 97.5)))
    print(f"[{pos} {name}] done, {len(reps)} replicates", flush=True)
if TAG: pd.DataFrame(raw).to_csv(f"{O}/refit_align_reps_{TAG}.csv", index=False)
else: pd.DataFrame(rows).to_csv(f"{O}/refit_bootstrap_alignment.csv", index=False)
