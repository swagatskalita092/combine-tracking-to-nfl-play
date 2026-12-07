# Do Combine Speed Measurements Improve NFL Movement Predictions Beyond Weight?

*An exploratory, player-level test of whether Combine measurements, including tracking data, predict NFL play beyond a position average. Claims are sized to about 60 players per position.*

## The short answer

Rookies arrive with a Combine file and few NFL snaps. We join Combine tracking and official results to the same players' regular-season tracking (510 players drafted 2023-25; 418 with a tracked 40-yard dash) and ask whether a prior built from Combine numbers predicts later play better than the position average. "Top speed" below is a player's average per-play maximum speed (yd/s).

**In short:** for defensive linemen, body weight predicts later top speed far better than a position average, and official 40 times or tracked speed add nothing detectable beyond it. For receivers the evidence is unclear. Nothing else improved.

- **DL top speed: weight predicts it.** Squared error falls from .284 (position average) to .136 with weight alone and .140 with the official 40 time, 10-yard split and weight, the only result meeting our pre-set rule after Holm correction (adjusted p < .001). Edge rushers average 4.6 yd/s per-play peak speed and interior linemen 3.8; scored against each play's alignment mean, the official prior's gain shrinks to .007 (refit CI -.009 to .023), consistent with weight partly reflecting alignment. A game-centered version keeps a positive gain (refit CI .047 to .266).
- **Receivers: unclear.** WR top speed meets the rule but not after Holm (adjusted p = .077), and only narrowly under the refit bootstrap (lower bound .001); the gain stays positive after alignment centering (refit CI .003 to .082) but includes zero after game centering (-.034 to .085). Holding weight and height fixed, tracked top speed correlates with in-game top speed at rank ρ = .44 (95% CI .18 to .62, n = 57) and the official 40 at .39 (.13 to .60). Tracked speed over weight alone includes zero throughout (-.003 to .053). The gauntlet drill, run while catching passes, did no better: its correlation with in-game top speed was .19 for receivers (-.09 to .46) and .17 for defensive backs (-.07 to .40).
- **Everything else:** all 28 intervals (7 outcomes, k = 0 and 25) for official or tracked priors against weight-only include zero; with about 50 players per test, meaningful gains remain possible, particularly for receiver speed. DB top speed, OL top speed, OL pressure and shape features showed no improvement.

**How a team could use this.** Any new Combine-based speed metric for defensive linemen should first beat a weight-based prior; official times did not. Example: linemen under 265 lb average 4.7 yd/s per-play peak speed, 265-295 lb 4.1 and over 295 lb 3.8 (n = 21, 19, 20). In the lightest and heaviest bands a faster-than-median official 40 separates nothing (+.02 and -.02 yd/s); in the middle band the faster half is .45 higher (CI .15 to .72), but 61% of its plays are at EDGE against 19% for the slower half, so the 40 may mark role. This is a retrospective benchmark, not a validated policy, and does not justify changing a depth chart, assignment or player grade.

## Data and the Combine-to-NFL link

- **Players.** 510 drafted players. Only 54-66 per position (TE 21) have 100 or more usable plays.
- **Combine side.** The 40-yard dash in `combine_tracking` (793 runs, 418 players) and `combine_results`.
- **NFL side.** `game_tracking_2023-25` gives per-play maximum speed (about 251,000 player-plays; split-half reliability of the player average 0.98). `player_play` gives DL get-off time (lower is faster), WR separation at pass forward (adjusted for route, cushion, coverage and alignment), OL pressure allowed (a per-snap flag) and DL alignment.
- **The link** is the player ID; position is the Combine label.

Combine clips start with the athlete already moving, so we use tracked speed, not tracked 40 times. Tracked 10-yard speed agrees with the official split weakly for receivers (r = -.17) and defensive backs (-.42). Draft classes differ: 2025 peak acceleration is 0.6 to 1.4 SD lower at every position (cause unknown), while top speed matches earlier classes for DL, WR and OL (within 0.13 SD) and shifts for DB (+0.6 SD) and TE (-0.8 SD).

## How decisions were fixed

Rules were written in dated notes, self-recorded rather than registered with a third party, so we call them "pre-set". Test 1's preceded any analysis relating outcomes to Combine features; Test 2's followed Test 1's null, and timestamps cannot exclude an earlier exploratory run. The Holm correction, weight ablation, influence checks and sensor arm were added afterwards; the weight-only comparison, alignment, game, class-shift and weight-band analyses followed outside reviews and a look at public notebooks. All results are exploratory.

## Does the sensor measure something the stopwatch does not?

![Figure 1](fig1_reliability_vs_redundancy.png)

Figure 1 plots ten tracked 40-yard-dash features, pooled across positions: repeatability across two runs (375 players) against the share fitted by official 40 time, 10-yard split and weight. Speed features repeat almost perfectly (r = .92 to .99) but are 89-97% fitted by those numbers; acceleration-shape features are less redundant (17-38%) but noisier (r = .24 to .50); none is both.

## Test 1: do tracking shape features add anything?

We fixed three shape features (speed maintenance, peak acceleration, yards to 95% of top speed), a stopwatch baseline (official 40, 10-yard split, weight) and four outcomes. A permutation test (shape features shuffled) gave one of eight p-values below .05 (DL top speed, .038, uncorrected). Cross-validated R² (repeated 5-fold across players) changed by +.002 for WR and DL top speed, -.002 for pooled top speed and -.035 to -.156 for the other five outcomes. Standardizing the features within position and draft class removed that one hit: no outcome gained and the smallest p was .22. No convincing improvement.

## Test 2: how much does a Combine-informed prior help?

For each outcome we shrink a player's early NFL average toward a prior (normal-normal empirical Bayes, a normal approximation even for the binary OL flag). We compare a **position-average prior**, a **weight-only prior** and an **official prior** (40 time, 10-yard split, weight). Evaluation is leave-one-player-out: the prior and variance components are refit without the test player, who contributes only his first k plays (k = 0, 10, 25, 50, 100), scored against his **last** 100 plays. Test players have 200+ qualifying plays.

The pre-set rule required the official prior's error-reduction interval to lie above zero at both k = 0 and k = 25, so a gain that fades with snaps is not claimed. An outcome's p-value is the larger of its two one-sided bootstrap p-values; Holm covers the seven outcomes of Table 2.

![Figure 2](fig2_error_vs_snaps.png)

Figure 2: the raw early average (green) is noisy; the official (blue) and weight-only (dashed) priors are nearly indistinguishable.

**Table 2. Held-out error at k = 0 (lower is better); gains are squared-error reductions.**

| Outcome | Test n | Position avg | Weight only | Official + weight | Official vs position avg, gain [pre-set CI] | Refit CI | Official vs weight-only, gain [refit CI] | Pre-set rule | Holm p |
|---|---|---|---|---|---|---|---|---|---|
| DL top speed | 51 | .284 | .136 | .140 | .144 [.090, .202] | [.082, .206] | -.004 [-.018, .007] | Met | .0007 |
| WR top speed | 48 | .119 | .087 | .078 | .042 [.004, .084] | [.001, .085] | .009 [-.014, .038] | Met | .077 |
| DL get-off | 37 | .0110 | .0079 | .0073 | .0037 [.0009, .0067] | [.0007, .0064] | .0006 [-.0012, .0023] | Not met | .138 |
| WR separation | 39 | .0495 | .0342 | .0381 | .0115 [-.0027, .0276] | [-.0089, .0290] | -.0039 [-.0146, .0006] | Not met | .591 |
| DB top speed | 55 | .113 | .115 | .116 | -.004 [-.011, .004] | [-.023, .008] | -.001 [-.018, .011] | Not met | 1 |
| OL top speed | 52 | .061 | .061 | .063 | -.002 [-.005, .001] | [-.018, .005] | -.002 [-.012, .005] | Not met | 1 |
| OL pressure | 48 | .00102 | .00101 | .00103 | -.00002 [-.00007, .00003] | [-.00019, .00008] | -.00002 [-.00017, .00007] | Not met | 1 |

Notes. Units differ by outcome. Pre-set intervals (and Holm) resample fixed held-out errors, which ignores refit uncertainty. "Refit CI" comes from 300 player-level bootstrap resamples that refit the prior and variance parameters each time, excluding every copy of the held-out player. Holm was not recomputed; for the two rule-met outcomes the refit intervals stay above zero at k = 0 (WR narrowly).

## What carries the prior: weight and role

![Figure 3](fig3_paired_vs_weight.png)

Figure 3 compares priors on the same players at k = 0, with refit intervals. Panel A: weight alone beats the position average for DL top speed; its gains for WR top speed, WR separation and DL get-off are borderline. Panels B and C: adding official times or tracked speed to weight never gives a detectable gain.

**Table 3. Top speed by alignment and game context, k = 0: gain in squared error [95% refit CI]** (WR role rows are in the notebook).

| Sample | Test n | Official vs position avg | Official vs weight-only | Tracked vs weight-only |
|---|---|---|---|---|
| DL, all plays, unadjusted | 51 | .144 [.082, .206] | -.004 [-.018, .007] | -.005 [-.022, .009] |
| DL, alignment-adjusted | 51 | .007 [-.009, .023] | -.005 [-.018, .003] | -.007 [-.024, .004] |
| DL, EDGE plays only | 23 | .096 [.024, .186] | -.003 [-.029, .008] | -.004 [-.043, .016] |
| DL, INTERIOR_LINE plays only | 27 | -.004 [-.048, .031] | -.006 [-.038, .005] | -.007 [-.050, .008] |
| DL, game-centered | 51 | .194 [.047, .266] | .0003 [-.028, .015] | -.005 [-.029, .018] |
| WR, alignment-adjusted | 48 | .042 [.003, .082] | .010 [-.012, .035] | .022 [-.0010, .051] |
| WR, game-centered | 48 | .034 [-.034, .085] | .002 [-.051, .042] | .015 [-.044, .053] |

With alignment means estimated only from training players, the DL gain falls from .144 to .007. Within EDGE plays weight alone still beats the position average at k = 0 and official times add nothing detectable; INTERIOR_LINE shows no gain for the official prior at k = 0 or 25. After adjustment weight alone keeps a small DL gain (refit CI .001 to .030). The drop is consistent with alignment contributing to weight's power; it does not identify role as the cause.

Game-centered rows subtract from each play the mean of the other tracked same-position players in its game, (training players only; plays with no other player, about 10%, use the overall mean). They test sensitivity to shared game conditions without correcting the player bootstrap, and their baselines differ, so gains are not comparable across rows. The WR alignment-adjusted gain is positive at k = 0 and 25 (.005 to .048 at k = 25); the game-centered WR gain includes zero at both (-.004 to .068). The tracked-speed gain over weight alone includes zero except marginally in one row: a lead, not a finding.

In a paired comparison of tracked-speed and stopwatch priors (6 outcomes, 5 snap counts), all 30 intervals include zero.

## Limitations

- **Small samples.** 21-55 test players per comparison; players share games, which the bootstrap ignores. Refit intervals use 300 resamples, so endpoints near zero are unstable (two small subgroups kept 291 and 298 usable replicates).
- **Many looks.** Holm covers the seven Table 2 outcomes; Test 1, Table 3, the weight bands, correlations and sensor comparisons are uncorrected.
- **Selection and scope.** Drafted players with 200+ plays; the 40-yard dash plus one gauntlet check; other drills untested.
- **Outcomes.** Top speed is movement demand, not effectiveness.

## Reproducibility

The public Kaggle notebook (https://www.kaggle.com/code/swagatskalita/combine-tracking-to-nfl-play) reproduces every figure and table with fixed seeds and publishes only figures and aggregate tables. Decision-rule notes and two independent reviews accompany the code (https://github.com/swagatskalita092/combine-tracking-to-nfl-play), released under an open-source licence.
