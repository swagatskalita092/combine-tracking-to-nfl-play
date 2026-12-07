# 14. Second review (after first submission) and what changed

Date: 2026-11-27. Status: exploratory; written after the first Kaggle submission, before the 2027-01-06 deadline.

An outside review of the submitted Writeup suggested (a) comparing every prior directly against the weight-only prior, (b) checking whether the DL result is an edge-vs-interior alignment effect, and (c) clearer football-facing wording and less jargon. Only aggregates and text were shared, no player rows.

Actions (scripts 19-21, all exploratory, none pre-set):
- `19_weight_only_comparison.py`: paired bootstrap CIs (4,000 resamples, seed 2027) for position-average, weight-only, official+weight and tracked+weight priors on identical players.
- `20_dl_role_split.py`: DL top speed scored per play against its alignment's mean (EDGE, INTERIOR_LINE from `player_play.lined_up_position`), by alignment, and for pass plays only. Includes an unadjusted run on the same players as a consistency check (it reproduces the main result: .271 to .140).
- `21_figure_paired.py`: new Figure 3 (paired differences), replacing the prior-weight (n0) figure.

Findings that changed the claims:
- Official 40 time, 10-yard split and tracked speed add no detectable gain over weight alone in any outcome; for DL top speed they are slightly worse.
- After alignment adjustment the official prior's gain over the position average is .004 (95% CI -.008 to .016) for DL top speed.

Writeup changes: new title and opening around weight and role; n0 demoted to the notebook; Table 3 (alignment); old ablation table and sensor figure removed from the Writeup (still in the notebook); wording fixes (permutation test described as a diagnostic, definition of "top speed", why the rule requires both k = 0 and k = 25).

## Self-audit before resubmission (2026-11-27)
Every new Writeup number was compared with the result CSVs. Fixes made:
- WR separation's weight-only gain is at k = 0 only (CI at k = 25 includes zero); the text now says so.
- "Body weight does the work" softened to "most of it is body weight" (WR top speed's official/tracked priors are nominally better, not detectably).
- Dominant-alignment share corrected from 94% to 95% (median), with 13% of players under 80%.
- Disclosed that one of eight permutation p-values (DL top speed, .038, uncorrected) is below .05.
- Figure 2 now includes the weight-only prior and an unambiguous "official prior" legend; Figure 3 title softened to "most of the gain".
Checked and unchanged: no official or tracked-speed prior beats weight-only with a CI above zero at any k in any outcome (main or alignment analysis); all 30 sensor-vs-stopwatch intervals include zero; Holm p-values and rule statuses match robustness_holm.csv; influence figures match influence.csv.
Superseded by the cross-fitting below.
Run order note: 14_figures.py reads weight_only_comparison.csv if present, so run script 19 before it (the notebook does).

## Third pass: outside review of the revised draft (2026-11-27) and responses
Valid and fixed:
- **Leakage in the alignment adjustment.** Alignment means were computed from all plays, including held-out players'. Script 20 now cross-fits them (re-estimated from the other players for every held-out player). DL result essentially unchanged: official prior vs position average .004 (95% CI -.008 to .016) before and after.
- Claims softened: title is now a question with a qualified answer; "most of it is weight" not "weight does the work"; recommendation reduced to a benchmark statement; explicit note that about 50 players cannot exclude modest gains.
- "No official or tracked prior shows a gain" corrected: the point estimates are positive for WR top speed; the statement is now about intervals, and the one detectable case (tracked speed, alignment-eligible WR cohort, k = 0) is reported and flagged as cohort-dependent.
- "Unadjusted row reproduces Table 2" corrected: it is the alignment-eligible baseline (gain .131 vs .144 on all 51 players).
- Figure 3 sentence about OL corrected (official times are detectably worse for DL and OL top speed, tracked speed for DL).
- The p-value construction (larger of k = 0 and k = 25 one-sided bootstrap p-values, then Holm over seven outcomes) is stated in the Writeup.
- "Dropbacks" now defined as plays with a recorded pass_result (completions, incompletions, sacks, scrambles, interceptions).
Checked, no change:
- **Unused shape features required for eligibility.** Rerun without the requirement (argv[3] = "relaxed") uses the identical players; every number is unchanged.
- "All 30 intervals include zero" is correct for the sensor-vs-stopwatch table (6 outcomes x 5 snap counts; OL pressure was not run there). The reviewer counted the 7-outcome weight table.
Not done: refitting inside player-level bootstrap resamples (kept as a stated limitation); a historical-deployment holdout (cohort too small).
New check from the same pass: WR alignment (WR vs SLOT_WR). Peak speeds are nearly identical (7.17 vs 7.08 yd/s) and adjustment changes nothing; WR top speed keeps its gain over the position average (alignment-adjusted .048, CI .010 to .091 at k = 0; k = 25 CI above zero). Tracked speed + weight vs weight-only is detectable at k = 0 in the 45-player alignment-eligible cohort (.028, CI .006 to .054) but not in the 48-player Table 2 cohort or at k = 25.

## Fourth pass: common cohort (2026-11-27)
The alignment analysis first dropped plays outside EDGE/INTERIOR_LINE (DL) and WR/SLOT_WR (WR), which cut the cohorts to 50 DL and 45 WR players and made the WR tracked-speed result depend on the cohort. Script 20 now keeps every play and gives each alignment value its own cross-fitted mean (an alignment unseen in training falls back to the overall training mean). The unadjusted rows now reproduce Table 2 exactly (DL 51, WR 48). Supersedes the numbers above:
- DL alignment-adjusted: official prior vs position average .007 (95% CI -.005 to .019); still no detectable gain.
- WR alignment-adjusted: official vs position average .042 (CI .006 to .083; k = 25 CI above zero). Tracked speed + weight vs weight-only: .022 (CI .002 to .047) at k = 0 and .008 (CI .0001 to .016) at k = 25; without the adjustment .021 (CI -.001 to .046) at k = 0 and .008 (CI -.001 to .017) at k = 25. The interval sits at the edge of zero either way, so it is reported as a lead.

## Fifth pass: full-refit player bootstrap (2026-11-27, script 22)
The earlier intervals resample fixed held-out errors and ignore refit uncertainty. Script 22 resamples players (300 times, all copies of a player together), refits the prior and variance components for every held-out player on the other resampled players, and takes percentile intervals. Intervals widen 2-4x on small comparisons. Consequences:
- Rule outcomes unchanged: DL top speed (refit CI .082 to .206 at k = 0) and WR top speed (.001 to .085; .005 to .054 at k = 25, so only just) still meet the rule; DL get-off, WR separation, DB/OL do not.
- All 28 intervals for official or tracked priors against weight-only (7 outcomes, k = 0 and 25) include zero. The earlier "official prior slightly worse than weight for DL and OL top speed" came from the narrow intervals and is removed.
- Weight-only vs position average: DL top speed detectable; WR top speed, WR separation and DL get-off borderline (lower bounds about zero). The earlier WR separation claim is removed.
- Not refit: the alignment analyses (Table 3 and the squares in Figure 3); the Writeup says their intervals are too narrow.

## Third pass (3 Dec 2026): refit bootstrap for the alignment analyses, DB/OL role check
- New `scripts/23_refit_bootstrap_alignment.py`: player-level bootstrap (300 resamples) that re-estimates the alignment means and refits the priors in every replicate, held-out copies excluded. Variants: DL (all plays adjusted, EDGE, INTERIOR_LINE), WR (adjusted, outside, slot), DB and OL (adjusted). Output `results/refit_bootstrap_alignment.csv`.
- Findings (k = 0, 95% intervals for the official prior's gain over position average): DL adjusted [-.009, .023]; EDGE [.024, .186]; INTERIOR [-.048, .031]; WR adjusted [.003, .082] (k = 25 [.005, .048]); DB adjusted [-.014, .019]; OL adjusted [-.012, .007].
- Weight-only vs position average after adjustment: DL [.001, .030] (small gain remains); WR [.001, .068].
- Tracked + weight vs weight-only, WR adjusted: k = 0 [-.001, .051], k = 25 [-.003, .025]: includes zero. The earlier "just excludes zero" claim (fixed-error interval) is removed.
- Figure 3 squares now use these refit intervals; Writeup caveat about narrow alignment intervals removed.
- Not done: shared-game dependence; team-ready tool.

## Fourth pass (3 Dec 2026): shared-game sensitivity
- Each play minus the mean of all same-position plays in its game (scripts 20 and 23, variant `game_adj`; the game mean includes the player's own plays: small, disclosed overlap).
- DL: official gain stays (.103 = 55% of position-average error; refit CI .053 to .148; k = 25 .024 to .103). WR: official gain falls to .016 (refit CI -.015 to .039; k = 25 -.005 to .030): the receiver signal is not robust to game conditions.
- Writeup retitled ("Mostly Not, and the Receiver Signal Is Fragile"); receiver bullet and closing sentence rewritten; Figure 3 gains two game-adjusted rows; limitations updated. Backup: writeup_v8_before_game_adj.md.

## Fifth pass (3 Dec 2026): second outside review (ChatGPT), correction of the game adjustment
- Review point accepted: the game benchmark of the fourth pass included the player's own plays and rested on few players (audit: ~2.7 distinct DL and ~2.5 WR players per game; a player supplied 43% of the DL and 50% of the WR game mean; 28% / 25% of games had a single player, so his adjusted value was exactly zero). The "does not survive game adjustment" claim for receivers came from that flawed adjustment and is withdrawn.
- Corrected variant `game_adj` (scripts 20 and 23): each play minus the mean of the OTHER tracked same-position players in its game, computed from training players inside each fold and bootstrap replicate; plays with no other player (about 10%) use the overall mean. Result: DL official gain stays positive (refit CI .047 to .266 at k = 0; .007 to .156 at k = 25); WR gain includes zero at both checkpoints (-.034 to .085; -.004 to .068), a noisy benchmark, so neither confirmed nor refuted.
- Identity check (script 22 with IDENT=1, every player once): all 56 comparisons equal script 19's leave-one-player-out results (max difference 1e-16).
- Variance floor (0.02 x position-average tau^2) never binds: 0% for every arm and outcome over 30 refit replicates (logged in script 22).
- Writeup: new neutral title, claims reworded to the intervals, Table 3 now shows refit intervals only (dropbacks-only row removed), limitations list shared games, 300 resamples, usable replicate counts (EDGE 298, SLOT 291), the weaker wording on Holm and refit.
- Review points not adopted: "35 sensor comparisons" (our file has 30 = 6 outcomes x 5 snap counts, all intervals include zero). Not done: refit of upstream WR-separation adjustment (disclosed wording "refit the prior and variance parameters").

## Sixth pass (3 Dec 2026): framing and structure
- Writeup: one-sentence verdict at the top, shorter bullets (alignment CI in the short answer now the refit interval, matching Table 3), a "How a team could use this" paragraph (benchmark a new Combine metric must beat; prior's edge shrinks with snaps, Figure 2), limitations corrected (Table 3 now uses refit intervals). Backup: writeup_v10_before_polish.md. Figures 1 and 2 reviewed, unchanged.

## Seventh pass (3 Dec 2026): notebook polish
- Notebook (42 cells): new title matching the Writeup, "findings in brief" and a section map at the top, runtime note (about 25-35 minutes), corrected description of the game-context check, an implementation-check cell (refit code with every player once must reproduce script 19, asserts max difference < 1e-9; local run 1.1e-16), and a final section 12 that regenerates Table 3 and recounts the 28 weight-only intervals from the saved results (local run: 28 of 28 include zero).

## Pass 8 (7 Dec 2026): after reading 13 public competitor notebooks
Public notebooks suggested four small checks (script 24, all exploratory, uncorrected): (A) tracked 40-yard-dash features by draft class within position (2025 peak acceleration is 0.6-1.4 SD lower at every position; top speed matches earlier classes for DL, WR, OL, shifts for DB +0.6 SD and TE -0.8 SD); (B) Test 1 repeated with shape features standardized within position and draft class (no outcome gained, smallest permutation p .22; the earlier nominal DL hit, p .038, did not survive); (C) size-adjusted rank correlations of tracked top speed and the official 40 with in-game top speed (WR .44 [.18, .62] and .39 [.13, .60]; DL .06 [-.14, .27] and .10 [-.12, .33]; DB and OL near zero); (D) DL top speed by weight band (4.7, 4.1, 3.8 yd/s) and what a faster official 40 adds within each band: nothing in the lightest and heaviest bands, +.45 [.15, .72] in the middle band, where the faster half lines up at EDGE on 61% of plays against 19% (so the 40 may be marking role). The Writeup gained a class-shift note, the receiver correlation, the weight-band example and the within-class Test 1 sentence; Table 3 dropped the two WR role rows (still in the notebook).

- Gauntlet check (7 Dec, after winners research): WR/DB gauntlet peak speed (0.5 s median filter) vs in-game top speed, size-adjusted: WR .19 [-.09,.46], DB .17 [-.07,.40]; no gain beyond size + official 40 or tracked 40 top speed. Script 25; verified on the executed Kaggle notebook (Version 3).
