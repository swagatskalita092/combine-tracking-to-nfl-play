# Do Combine speed and tracking predict NFL movement beyond body weight?

Code, decision-rule notes and aggregate results for my entry in the **NFL Big Data Bowl 2027 (Open Track)**.

- Kaggle notebook (reproduces every number and figure): https://www.kaggle.com/code/swagatskalita/combine-tracking-to-nfl-play
- Question: for players drafted 2023-25, do Combine numbers (official results and the Combine tracking system) predict how they play in NFL regular-season games better than the position average, and what do they add beyond body weight?

## Main findings

- Only **DL in-game top speed** meets the pre-set rule and survives Holm correction (adjusted p = .0007; held-out error .284 to .140 at k = 0). WR top speed meets the rule but fails Holm correction (adjusted p = .077). DL get-off, WR separation and the DB/OL outcomes do not meet it.
- **Weight alone does as well**: against a weight-only prior, adding the official 40 time and 10-yard split or tracked speed gives no detectable gain in any outcome (DL top speed is slightly worse).
- **The DL result is largely alignment.** Edge rushers average higher per-play peak speed than interior linemen. Scoring each play against its alignment's mean (estimated from other players only), the official prior's gain over the position average is no longer detectable (.007, 95% CI -.005 to .019).
- **Receivers differ.** Outside and slot receivers have similar peak speeds, the WR top-speed gain survives alignment adjustment, and tracked speed + weight is nominally the best prior (its gain over weight-only sits at the edge of zero: just above with alignment adjustment, just below without). These checks were added after outside reviews and are exploratory.
- Tracked 40-yard-dash shape features add no detectable value over the stopwatch numbers, and the tracked-speed prior is not detectably different from the stopwatch prior.

## Layout

| Path | Contents |
|---|---|
| `notebook/` | The Kaggle notebook (no outputs), built from the scripts by `scripts/15_build_notebook.py` |
| `scripts/` | Analysis scripts in run order (00-21; 19-21 are the weight-only comparison, DL alignment split and Figure 3) |
| `writeup/` | The final Kaggle Writeup text (markdown) |
| `notes/` | Dated notes: data map, decision rules written before each analysis (05, 07), results, reviews and responses (10-13). These are self-recorded, not registered with a third party |
| `results/` | Aggregate result tables only (no player-level rows) |
| `figures/` | Writeup figures (Figure 3 is `fig3_paired_vs_weight.png`; the n0 and sensor-vs-stopwatch figures are supplementary) |

## Reproducing

The competition data is licensed CC BY-NC 4.0 and **is not included**. Download it from the competition page, then either run the Kaggle notebook (it finds the data under `/kaggle/input`) or run the scripts locally:

```
python scripts/15_build_notebook.py          # rebuilds notebook/combine_tracking_to_nfl_prior.ipynb
# or run the scripts in numeric order; the data directory is the first argument
```

The notebook (`notebook/`) shows the exact argument order for each script.

## Licence

Code and notes: MIT (see `LICENSE`). The competition data is not covered by this licence and is not redistributed here.
