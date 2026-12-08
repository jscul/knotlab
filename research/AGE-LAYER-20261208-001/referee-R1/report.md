# Referee report R1: AGE-LAYER-20261208-001

**Verdict: confirmed with fixes.**
- **The computation is right.** Both jobs I reran black-box are byte-identical to the stored outputs. Every stored fact's metadata recomputes, and my own SAT code confirms the 149 facts I sampled. My own decision code gives the same T, weight and verdict on all four arms.
- **The one-law 9/10 verdict survives every other matching I tried.** It is negative on 8 of 8 histories under each matching tested by history. It sits mainly at six names and at reads 400 to 600.
- **The closed 94 verdict is not evidence of no layer effect.** A layer effect of the kinds study's size would have been seen only 23% to 43% of the time. The interval for T includes the arm's own unmatched difference.
- **The finding overclaims** on closed 94 ("disappears", "equally often", "there ... is age") and in widening the result to "a built lower". The fixes are changes of wording, not new runs.

**Frozen files:**
- `sha256sum -c frozen.sha256` passes for `instrument.md`, `cohorts.py`, `analyze_age.py` and `../KINDS-UP-20261208-001/kinds.py`.
- I reviewed `finding.md` at sha256 449b3077…41aad.
- `decision.md` did not exist when I reviewed.

**Independence:** none of my checks import the authors' modules. Only `cohorts.py` was run, as a black box. My helpers are:
- `rlib.py`: rebuilds stages and runs SAT with Glucose4, where the authors use CaDiCaL.
- `rstat.py`: a numpy statistic and a within-stratum permutation null.

## 1. Reproduction and recheck of stored implied knots

**Black-box runs** (in `repro/`):
- `out/A_s9_b3000.json` is byte-identical (sha256 39da2fe4…).
- `out/l94_closed_s12.json` is byte-identical (sha256 eb3e7f81…).

**Stage rule:** on all 16 histories, names are born in order. "Every knot before name N first appears" equals the authors' rule at every read: every knot before the first knot holding a name of at least N.

**Every stored row, metadata only (25,640 rows).** I rebuilt each stage from the raw history or tape without `guard.py`. There were no mismatches in:
- class membership;
- least, mean and greatest knots per name;
- knots meeting the set in two or more names;
- size, and missed words equal to twice the pairs.

**SAT recheck of 149 rows** across every arm and class: 83 one-pair, 11 two-pair, 48 three-pair and 7 four-pair facts. For each row:
- the missed words recompute exactly;
- the missed words are closed under complement;
- every part is free, checked directly: every word on S minus each name has a state.

There were no failures.

## 2. The frozen decision recomputed

| Arm | T (mine = theirs) | Lesser-count total | p (mine / theirs) | Verdict (mine = theirs) |
|---|---:|---:|---:|---|
| Closed 94 | −0.0057 | 273 | 0.618 / 0.627 | age, not layer |
| One law 9/10 | −0.0622 | 433 | 0.0005 / 0.0005 | lower richer |
| Open 94 | +0.0855 | 6 | 0.426 / 0.421 | not separated |
| One law 1/2 | 0.0 | 10 | 1.0 / 1.0 | not separated |

The p values differ only by Monte Carlo. These also match:
- the cross-read results;
- the matched-age table;
- all 16 per-history T values in `posthoc.json`;
- the check counts (none).

**Per history, one law 9/10:**
- Same read: 8 of 8 are negative (two-sided sign test 0.0078). Only seeds 0 and 8 reach p < 0.05 on their own (0.045 and 0.005).
- Cross read: 8 of 8 are negative, 6 of them below 0.05 on their own.

**Per tape, closed 94:** 6 of 8 are negative (sign test 0.29).

## 3. Is the 9/10 "lower richer" an artefact of the strata? No

Every variant keeps stage, read and size in the stratum and changes only the match on knots per name.

| Matching (added to stage, read, size) | T | Total | p | Histories negative |
|---|---:|---:|---:|---:|
| Frozen: band of mean | −0.062 | 433 | 0.0005 | 8/8 |
| Band of least knots per name | −0.085 | 1,959 | 0.0005 | 8/8 |
| Band of greatest | −0.132 | 1,085 | 0.0005 | 8/8 |
| Band of knots meeting in 2+ names | −0.119 | 2,817 | 0.0005 | 8/8 |
| Meeting in 2+ names, exact | −0.115 | 2,721 | 0.0005 | |
| Mean without the set's greatest name | −0.057 | 593 | 0.0005 | |
| Mean × least × greatest bands | −0.078 | 306 | 0.0005 | 8/8 |
| Mean × least × greatest × meeting bands | −0.097 | 259 | 0.0005 | |
| Mean in unit-wide bands | −0.057 | 252 | 0.0065 | |
| Unit-wide mean × greatest (width 4) | −0.100 | 137 | 0.001 | |
| Least exact × greatest (width 3) × meeting exact | −0.094 | 59 | 0.077 | |
| Frozen + tertile of the knots per name of the surrounding names | −0.092 | 218 | 0.0005 | |
| Frozen + tertile of when the set's knots were laid | −0.038 | 133 | 0.094 | |

The surrounding names are the names that share a knot with the set, outside it.

- **A few very high-degree first names do not drive it.** It holds when the match is on the greatest, or on the mean without the greatest name. It holds without sets holding names 0 to 9 (−0.052, p 0.0005). It holds when sets above the upper class's greatest are dropped (−0.069, p 0.0005).
- **Residual imbalance inside the frozen bands does not drive it.** Inside the frozen strata, lower sets average 13.7 knots per name against 12.0 for upper sets. Unit-wide bands remove that gap and keep the verdict.
- **Hit weighting does not drive it.** 25,631 of the 25,640 facts were found exactly once, so "hits over pairs" is in effect 1/pairs. Counting each set once gives T −0.091 (p 0.0005).
- **By size, it is mainly a six-name result.**
  - Six names: T −0.143 (p 0.0005).
  - Five names: −0.024 (p 0.054).
  - Four names: −0.011 (p 0.50).
- **By read, it appears from read 400 on.**
  - Reads 200 and 300: +0.14 and +0.02, not separated.
  - Reads 400, 500 and 600: −0.036, −0.082 and −0.087.
- **Knots per name explain about half of it.** Unmatched (stage, read and size only), T is −0.130; the frozen matching takes it to −0.062.
- **When a set's knots were laid is the one match that loses significance.** The sign stays negative, but the overlap is thin: the median position in the stage is 0.37 for lower sets against 0.53 for upper sets. So the finding's guess, "their knots were laid when the stage was small", is neither supported nor excluded.
- **Richer surroundings do not explain it.** The lower sets' surrounding names are richer (16.9 against 14.0 knots per name), but matching on them keeps T at −0.092.

## 4. Closed 94 "age, not layer": power

I planted controls in the real closed 94 rows. Each upper-born multi-pair set was turned into a one-pair set with chance 1 − ρ, so the upper class's multi-pair share is multiplied by ρ in every stratum. Each ρ was run on 300 plants with 500 permutations each.

| ρ (upper share / lower share) | Source | Mean T | Power (p < 0.05) |
|---|---|---:|---:|
| 0.65 | kinds referee, six names (11% against 17%) | −0.017 | 0.23 |
| 0.57 | kinds referee, seven names (17% against 30%) | −0.020 | 0.43 |
| 0.48 | this study, unmatched, six names | −0.023 | 0.79 |
| 0.30 | — | −0.028 | 0.98 |

- **Interval for T:** the stratified bootstrap 95% interval is [−0.028, +0.014]. With the tape as the unit it is −0.008 [−0.020, +0.004].
- **Unmatched T:** −0.023 (p 0.026). At six names the shares are 18% against 9% counting sets, close to the kinds study's 17% against 11%.
- **The point estimate is consistent with age.** Matching removes about three quarters of the unmatched difference.
- **But a layer effect of the kinds study's size could not reliably have been seen** (power 23% to 43%). The rule's "total of at least 50" is a minimum count, not a test of power.
- **Most of the weight sits where the shares are near zero.** 179 of the 273 total is at four and five names, where the multi-pair share is 1% to 3%.

## 5. Overclaims and the predictions

**`finding.md` (as of 11:32)**
- **Title and first line overclaim.** "On a built lower 'poorer above' is knots per name" and "disappears on a lower built by another law" go beyond item 4. The result also comes from one built lower: open 94, the other one, is not separated.
- **The closed 94 bullet overclaims.** "Miss two or more pairs equally often" and "there the kinds study's 'poorer above' is age" go beyond the evidence for the same reason.
- **"The same knots per name"** should be "the same band of mean knots per name".
- **"On all 8 histories"** is true of the signs (sign test 0.008), but only 2 of 8 are significant on their own.
- **The meeting-band result is after the fact** and is not marked so in its bullet.
- **What the finding leaves out:**
  - the 9/10 effect sits mainly at six names and reads 400 to 600;
  - matching on knots per name halves the unmatched 9/10 difference.
- **The medians are slightly off.** "10 to 20 against 5 to 9" should be 9.5 to 17.5 against 5 to 8.5 (or 10 to 18 against 5 to 9 from the job summaries).
- **"Not shown: Built lowers and one law, side by side" mixes two questions.** The two arms' T do differ, by about 3.3 null standard deviations (rough). What is not separated is whether closed 94's matched layer effect is zero.
- **"Not shown: Matching on extremes" is now done** (item 3), and the verdict survives.

**Predictions:** my scoring agrees with the finding's on all nine.
- **Sign split no worse than 5 to 3** fails at 8 to 0. The advisor expected near-level strata, so "fails" is the right reading.
- **Cross read, cohort 0 richer on 6 of 8** holds at 8 of 8.
- **Three times the facts per probe** holds at 87 times (68.7 against 0.79 per 1,000 probes).
- **Matched age 400, 7 of 8** fails at 6 of 8.
- **At least 1.6 times the knots per name** holds in all 24 cells; the least ratio is 2.04 by means and 1.86 by medians.
- **Fewer than ten later facts at 1/2** holds in all 24 cells, each holding 0 to 4.
- **The three check predictions:** none occurred. That fails the 0.88 prediction; the 0.40 and 0.03 events did not happen.

## Fixes needed

1. **Closed 94: title, first line and bullet.** Give the shrinkage and the interval: −0.023 unmatched (p 0.026) to −0.006 matched (p 0.63), 95% interval [−0.028, +0.014]. Give the power: 23% at the kinds study's six-name ratio, 43% at its seven-name ratio. Conclude "consistent with age; a layer effect of the kinds study's size is not excluded."
2. **"On a built lower" → "on closed 94".**
3. **Say where the 9/10 effect sits:** six names and reads 400 to 600. Say that matching on knots per name halves the unmatched difference (−0.130 to −0.062).
4. **Mark the meeting-band result as after the fact.** Add the referee's other matchings, all surviving with 8 of 8 histories negative where tested by history, and replace "Not shown: Matching on extremes".
5. **Cite the laying-time match as inconclusive** (T −0.038, p 0.094, total 133, thin overlap). Keep the guess about when knots were laid marked as untested.
6. **Fix two wordings:** "the same knots per name" → "the same band of mean knots per name". "On all 8 histories" → "negative on all 8 histories (sign test 0.008; 2 significant on their own)".
7. **State that each fact was found once.** Hits are 1 for 25,631 of 25,640 facts, so the weighting is in effect 1/pairs and the probes are far from exhausting the facts.
8. **Correct the medians.**
9. **Reword "Built lowers and one law, side by side"** to say the arms differ, and that what is open is a zero layer effect on closed 94.
10. **In `decision.md`, when written:** never give the closed 94 label "age" without its power.

## Not checked

- **`decision.md`:** it did not exist when I reviewed.
- **The other 30 jobs:** only 2 of 32 were rerun black-box; for the rest, only the metadata of every row and 149 SAT-checked rows.
- **Implied knots the sampler might drop:** I wrote no independent sampler. Code reading only; its keep rule matches the definition.
- **Whether 1/pairs exactly corrects how often a fact is found:** a probe can hold several cores, and this crowding differs between the dense lower pool and the sparse upper pool.
- **Sets sharing names:** the permutation null treats sets as interchangeable, though they share names. I did not build a null that allows for this; the history-level signs and the tape-level interval cover it in part.
- **KINDS-UP's records:** I did not recheck its recount of the checks or its pooled shares, which I used only to set ρ.
- **Open 94 and one law at 1/2:** no analysis beyond the frozen numbers.

All my scripts, results and logs are in this folder:
- `rlib.py`, `rstat.py`: my own stage, SAT and statistic code
- `repro/`: the two black-box reruns
- `check1_recheck.*`: item 1
- `check2_decision.*`: item 2
- `check3_matchings.*`, `check3b_surroundings.*`, `check3c_history_signs.*`: item 3
- `check4_power.*`: item 4
- `check5_predictions.*`: item 5

I edited no other file and committed nothing.
