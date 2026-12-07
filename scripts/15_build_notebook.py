# Builds the public Kaggle notebook (notebook/combine_tracking_to_nfl_prior.ipynb) from the analysis scripts.
import json, os, sys
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here)
def md(t): return {"cell_type":"markdown","metadata":{},"source":t.strip("\n").splitlines(True)}
def code(t): return {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":t.strip("\n").splitlines(True)}
def script(name,argv_expr,skip_head=0):
    s=open(os.path.join(here,name)).read()
    return code(f"import sys\nsys.argv = {argv_expr}\n# --- {name} ---\n"+s)
cells=[]
cells.append(md("""
# Do Combine speed measurements improve NFL movement predictions beyond weight?
**NFL Big Data Bowl 2027, Open Track.** This notebook reproduces every number and figure in the Writeup. **A full run takes about 25-35 minutes** (the two refit bootstraps in section 10 take most of it); all seeds are fixed.

**Findings in brief (all exploratory; intervals are in the Writeup and in section 12 below).**
- *DL top speed:* body weight predicts it (held-out squared error .284 with the position average, .136 with weight alone); official 40 time and 10-yd split add nothing detectable (.140). After alignment adjustment the official gain over the position average is not detectable.
- *Receivers:* unclear. WR top speed meets the pre-set rule narrowly and not after Holm correction; the intervals include zero after game centering.
- *Every outcome:* official or tracked priors against a weight-only prior, all 28 intervals include zero (section 12 recounts them).
- *DB top speed, OL top speed, OL pressure allowed, tracking shape features:* no improvement shown.
- *Checks added after reading public notebooks (section 10, last cell):* 2025 peak acceleration runs 0.6-1.4 SD lower at every position, while tracked top speed matches earlier classes for DL, WR and OL; Test 1 with within-class features finds no gain; size-adjusted rank correlations with in-game top speed; DL top speed by weight band.

**Map.** Sections 1-5: data and outcomes. 6: Test 1 (shape features). 7: Test 2 (priors, pre-set rule, Table 2). 8-9: sensor vs stopwatch, robustness. 10: weight-only comparison, alignment, refit bootstraps, game-context check, implementation check, class-shift / correlation / weight-band checks. 11: figures. 12: the Writeup's Table 3 and headline numbers regenerated from the saved results.

**Question.** For players drafted 2023-25, does what the Combine tracking system measures (position-specific drills at 10 Hz) predict how those players play in NFL regular-season games (player tracking, 2023-25), and how much weight does a Combine-informed prior deserve relative to a player's own early NFL plays?

**Design (decision rules written down in dated notes before the analyses they govern; self-recorded, not registered with a third party, see Writeup).**
1. *Unit of analysis is the player*, not the play. About 60-66 players per position have at least 100 usable snaps, so claims are sized to that.
2. *Combine tracking → NFL linkage.* Combine tracking features (tracked 40-yard-dash speed profile) are joined by `nfl_id` to NFL tracking outcomes: in-game top speed (from `game_tracking_*`), and NGS-style outcomes in `player_play` (DL get-off time, WR route separation, OL pressure allowed).
3. *Value of a Combine prior* is measured as held-out error: empirical-Bayes priors built from Combine numbers are compared with a position-average prior and a weight-only prior, evaluated leave-one-player-out on each player's *later* 100 plays. A model-implied prior weight (n0, independent-play equivalents) is reported as a secondary quantity.
4. *Sensor vs stopwatch* (exploratory, added after the main analysis): is the tracked speed profile a better prior than the official stopwatch numbers?

Data are used under the competition's CC BY-NC 4.0 terms; nothing is redistributed.
"""))
cells.append(code("""
import os, glob, sys, subprocess
# Locate the competition data (Kaggle) or fall back to a local path.
cands = glob.glob("/kaggle/input/**/combine_results.csv", recursive=True)
DATA = os.path.dirname(cands[0]) if cands else os.environ.get("BDB_DATA", ".")
ON_KAGGLE = os.path.isdir("/kaggle/working")
# Player/play-level intermediates (derived from the competition data) go to temp storage and are NOT published
# with the notebook; only figures and aggregate result tables are copied to the public output folder below.
OUTDIR = os.environ.get("BDB_OUT") or ("/kaggle/temp/work" if ON_KAGGLE else "outputs")
try: os.makedirs(OUTDIR, exist_ok=True)
except OSError: OUTDIR = "/tmp/bdb_work"; os.makedirs(OUTDIR, exist_ok=True)
print("data:", DATA); print("outputs:", OUTDIR)
print(sorted(os.listdir(DATA)))
"""))
cells.append(md("## 1. Which positions have enough data? (position audit)"))
cells.append(script("03_position_audit.py",'["x", DATA]'))
cells.append(md("The audit above covers DL, DB, WR and TE; the next cell covers OL pass-protection coverage and the spread of pressure rates."))
cells.append(script("02_ol_feasibility.py",'["x", DATA]'))
cells.append(md("## 2. Sanity check: is the Combine sensor pipeline measuring speed correctly?\nTracked top speed in the 40-yard dash should track the official time. (Tracked 40 times are not comparable to official times because the clips start with the player already in motion, so we use speed levels, not times.)"))
cells.append(script("07_sanity_speed.py",'["x", DATA]'))
cells.append(md("## 3. Combine tracking features from the 40-yard dash\nDownfield position (not the `dis` column, which undercounts distance) gives speed levels (10/20/30 yd, top speed) and shape features (peak acceleration, yards to 95% of top speed, time of top speed, speed maintenance)."))
cells.append(script("08_forty_profile.py",'["x", DATA, OUTDIR + "/forty_run_features.csv"]'))
cells.append(md("## 4. Negative result worth stating: route-break features at the Combine have no cross-route reliability\nEach receiver runs each route once, so a 'route-break' feature would have to repeat across *different* routes. It does not, so it cannot be a stable player trait."))
cells.append(script("05_wr_rep_features.py",'["x", DATA, OUTDIR + "/wr_rep_features.csv"]'))
cells.append(script("06_wr_reliability.py",'["x", DATA, OUTDIR + "/wr_rep_features.csv"]'))
cells.append(md("## 5. NFL outcomes: in-game top speed per play\nMax tracked speed on each regular-season play for the drafted players (split-half reliability of the per-player figure is ~0.98)."))
cells.append(script("09_ingame_speed.py",'["x", DATA, OUTDIR + "/ingame_speed.csv"]'))
cells.append(md("## 6. Test 1 (pre-set): do tracking *shape* features add predictive value beyond the stopwatch?\nCross-validated R² gain over a baseline of official 40 time, 10-yd split and weight. Expectation recorded beforehand: small. Result: no detectable gain."))
cells.append(script("10_translation_test.py",'["x", DATA, OUTDIR]'))
cells.append(md("## 7. Test 2 (pre-set rule): how much does a Combine-informed prior help?\nLeave-one-player-out empirical-Bayes shrinkage. Pre-set claim rule (written down in a dated note before this analysis): the CI for MSE(position mean) − MSE(Combine prior) must exclude 0 at both k = 0 and k = 25 early snaps."))
cells.append(script("12_snaps_equivalent.py",'["x", DATA, OUTDIR]'))
cells.append(md("## 8. Exploratory (post hoc): tracked-sensor prior vs official-stopwatch prior\nSame players, same outcomes. Also reports CIs for each prior against the position average."))
cells.append(script("13_sensor_vs_stopwatch.py",'["x", DATA, OUTDIR]'))
cells.append(md("## 9. Robustness: multiplicity, seeds, and which Combine variable carries the prior\nHolm correction across the seven outcomes (added after the fact), single-player influence on the gains, the claim rule under five other bootstrap seeds, an ablation of the prior (full / body weight only / 40 time + 10-yd split only), player-bootstrap ranges for the prior weights, and tracked-vs-official agreement within position."))
cells.append(code("# Source of step 7 (12_snaps_equivalent.py), reused by the robustness checks below\nSRC12 = " + repr(open(os.path.join(here, "12_snaps_equivalent.py")).read())))
cells.append(script("16_robustness.py",'["x", DATA, OUTDIR]'))
cells.append(script("17_ablation_and_uncertainty.py",'["x", DATA, OUTDIR]'))
cells.append(md("Sensitivity: the WR separation adjustment (route, coverage, alignment, cushion) refit without each held-out player."))
cells.append(script("18_wr_adjustment_holdout.py",'["x", DATA, OUTDIR]'))
cells.append(md("## 10. Added after review: paired comparison against a weight-only prior, and DL top speed by alignment\nExploratory. The first cell compares the position-average, weight-only, official (40 time, 10-yd split, weight) and tracked-speed (plus weight) priors on identical players with paired bootstrap CIs. The second scores top speed relative to each play's alignment mean (DL: EDGE vs INTERIOR_LINE; WR: WR vs SLOT_WR, from `player_play`), within each alignment, and for DL dropbacks only. Alignment means are cross-fitted: for every held-out player they are re-estimated from the other players' plays only."))
cells.append(script("19_weight_only_comparison.py",'["x", DATA, OUTDIR]'))
cells.append(script("20_dl_role_split.py",'["x", DATA, OUTDIR]'))
cells.append(md("**Refit bootstrap (about 8-15 minutes).** Resamples players with replacement (300 times), refits the priors for every held-out player on the other resampled players, and reports percentile intervals. This adds the refit uncertainty that the fixed-error intervals above ignore."))
cells.append(script("22_refit_bootstrap.py",'["x", DATA, OUTDIR]'))
cells.append(md("**Refit bootstrap for the alignment analyses (about 8-12 minutes).** Same procedure as above, but the alignment means are also re-estimated from the other resampled players in every replicate. Covers DL and WR (all plays, and each alignment alone) plus DB and OL with alignment adjustment, and a game-context sensitivity check (each play minus the mean of the OTHER tracked same-position players in its game, computed from training players only; DL and WR). The player bootstrap still treats players as independent: the game check tests sensitivity and does not correct for shared games."))
cells.append(script("23_refit_bootstrap_alignment.py",'["x", DATA, OUTDIR]'))
cells.append(md("**Implementation check.** Run the refit code once with every player drawn exactly once (no resampling). It must reproduce the ordinary leave-one-player-out gains of the paired comparison above; any difference would mean a bug in the bootstrap code."))
cells.append(code("SRC22 = " + repr(open(os.path.join(here, "22_refit_bootstrap.py")).read()) + """
import contextlib, io
import numpy as np, pandas as pd
os.environ["IDENT"] = "1"; _argv = sys.argv; sys.argv = ["x", DATA, OUTDIR, "1", "2027", "ident", "0", "1"]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(SRC22, "22_refit_bootstrap.py", "exec"), {"SRC12": SRC12, "__name__": "__main__"})
os.environ.pop("IDENT"); sys.argv = _argv
r = pd.read_csv(f"{OUTDIR}/refit_reps_ident.csv"); w = pd.read_csv(f"{OUTDIR}/weight_only_comparison.csv")
w["off_vs_pos"] = w.mse_pos - w.mse_off; w["wt_vs_pos"] = w.mse_pos - w.mse_wt; w["off_vs_wt"] = w.mse_wt - w.mse_off; w["sens_vs_wt"] = w.mse_wt - w.mse_sens
m = r.merge(w.melt(id_vars=["outcome", "k"], value_vars=["off_vs_pos", "wt_vs_pos", "off_vs_wt", "sens_vs_wt"], var_name="comparison", value_name="ordinary"), on=["outcome", "k", "comparison"])
d = (m.value - m.ordinary).abs().max()
print(f"identity check: {len(m)} comparisons, max absolute difference {d:.2e}"); assert len(m) > 0 and d < 1e-9
"""))
cells.append(md("**Class shift, Test 1 with within-class features, size-adjusted correlations and DL weight bands (about 2 minutes).** Added after a look at public notebooks. (A) tracked 40-yard-dash features by draft class within position; (B) the Test 1 code of step 6 rerun with the three shape features standardized within position and draft class; (C) rank correlation of tracked top speed and of the official 40 with in-game top speed, weight and height held fixed, player bootstrap; (D) DL in-game top speed by Combine weight band, with the share of plays at EDGE. Exploratory and uncorrected for multiple comparisons."))
cells.append(code("# Source of step 6 (10_translation_test.py), reused by the within-class rerun below\nSRC10 = " + repr(open(os.path.join(here, "10_translation_test.py")).read())))
cells.append(script("24_class_shift_correlations_weightbands.py",'["x", DATA, OUTDIR]'))
cells.append(md("Added after researching public analyses of tracked combine data: the WR and DB gauntlet drill (tracked peak speed with 0.5 s median filter) against in-game top speed, size-adjusted, next to the 40."))
cells.append(script("25_gauntlet_speed.py",'["x", DATA, OUTDIR]'))
cells.append(md("## 11. Figures\nFigure 3 of the Writeup is `fig3_paired_vs_weight.png` (script 21). The earlier prior-weight (n0) and sensor-vs-stopwatch figures are kept here as supplementary."))
cells.append(script("14_figures.py",'["x", DATA, OUTDIR]'))
cells.append(script("21_figure_paired.py",'["x", OUTDIR]'))
cells.append(code("""
import shutil
from IPython.display import Image, display
RESULTS = "/kaggle/working/results" if ON_KAGGLE else OUTDIR + "/results"
os.makedirs(RESULTS, exist_ok=True)
for f in ("translation_results.csv", "snaps_equivalent_results.csv", "sensor_vs_stopwatch.csv", "robustness_holm.csv", "ablation.csv", "n0_bootstrap.csv", "sensor_agreement_by_position.csv", "influence.csv", "wr_adjustment_holdout.csv", "weight_only_comparison.csv", "dl_role_split.csv", "wr_role_split.csv", "refit_bootstrap.csv", "refit_bootstrap_alignment.csv", "class_shift.csv", "translation_results_withinclass.csv", "speed_correlations.csv", "dl_weight_bands.csv", "gauntlet_speed.csv"):   # aggregate tables only
    shutil.copy(f"{OUTDIR}/{f}", RESULTS)
for f in sorted(os.listdir(f"{OUTDIR}/figures")):
    shutil.copy(f"{OUTDIR}/figures/{f}", RESULTS); display(Image(f"{RESULTS}/{f}"))
print("published to", RESULTS, ":", sorted(os.listdir(RESULTS)))
"""))
cells.append(md("## 12. The Writeup's Table 3 and headline numbers, regenerated from the saved results\nGains are reductions in held-out squared error at k = 0 with 95% refit-bootstrap intervals. Game-centered rows have different baselines, so gains are not comparable across rows."))
cells.append(code("""
import numpy as np, pandas as pd
O = OUTDIR
S = pd.read_csv(f"{O}/dl_role_split.csv"); S = S[S.k == 0].set_index("variant"); SW = pd.read_csv(f"{O}/wr_role_split.csv"); SW = SW[SW.k == 0].set_index("variant")
RA = pd.read_csv(f"{O}/refit_bootstrap_alignment.csv"); RA = RA[RA.k == 0].set_index(["pos", "variant", "comparison"])
RF = pd.read_csv(f"{O}/refit_bootstrap.csv")
def f(x): return (f"{x:.4f}" if abs(x) < .001 else f"{x:.3f}").replace("0.", ".")
def cell(g, lo, hi): return f"{f(g)} [{f(lo)}, {f(hi)}]"
rows = []
def add(label, n, r, get): rows.append([label, n] + [cell(r[f"gain_{c}"], *get(c)) for c in ("off_vs_pos", "off_vs_wt", "sens_vs_wt")])
R0 = RF[RF.k == 0].set_index(["outcome", "comparison"])
add("DL, all plays, unadjusted", 51, S.loc["raw_all"], lambda c: (R0.loc[("DL in-game top speed", c), "lo"], R0.loc[("DL in-game top speed", c), "hi"]))
for lab, v, n in (("DL, alignment-adjusted", "adj_all", 51), ("DL, EDGE plays only", "edge", 23), ("DL, INTERIOR_LINE plays only", "interior", 27), ("DL, game-centered", "game_adj", 51)):
    add(lab, n, S.loc[v], lambda c, v=v: (RA.loc[("DL", v, c), "lo"], RA.loc[("DL", v, c), "hi"]))
for lab, v, n in (("WR, alignment-adjusted", "adj_all", 48), ("WR, outside (WR) plays only", "outside", 32), ("WR, SLOT_WR plays only", "slot", 21), ("WR, game-centered", "game_adj", 48)):
    add(lab, n, SW.loc[v], lambda c, v=v: (RA.loc[("WR", v, c), "lo"], RA.loc[("WR", v, c), "hi"]))
print(pd.DataFrame(rows, columns=["Sample", "Test n", "Official vs position avg", "Official vs weight-only", "Tracked vs weight-only"]).to_string(index=False))
W = pd.read_csv(f"{O}/weight_only_comparison.csv"); x = W[(W.k == 0) & (W.outcome == "DL in-game top speed")].iloc[0]
print(f"\\nDL top speed, k = 0: position average {x.mse_pos:.3f}, weight only {x.mse_wt:.3f}, official {x.mse_off:.3f}")
c = RF[RF.comparison.isin(["off_vs_wt", "sens_vs_wt"])]; z = ((c.lo <= 0) & (c.hi >= 0)).sum()
print(f"Official or tracked prior vs weight-only, refit intervals that include zero: {z} of {len(c)}")
"""))
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":5}
os.makedirs(os.path.join(root,"notebook"),exist_ok=True)
out=os.path.join(root,"notebook","combine_tracking_to_nfl_prior.ipynb"); json.dump(nb,open(out,"w"),indent=1)
# also a flat .py for verification runs
py=["# auto-generated from the notebook for verification"]+["".join(c["source"]) for c in cells if c["cell_type"]=="code"]
open(os.path.join(root,"notebook","_flat_check.py"),"w").write("\n\n".join(py))
print("wrote",out,len(cells),"cells")
