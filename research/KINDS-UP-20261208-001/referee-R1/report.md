# Referee report R1 · KINDS-UP-20261208-001

The referee was an independent Claude Opus subagent working from [the brief](brief.md) with its own library (`reflib.py`: Glucose4 with all-SAT enumeration, and z3). It imported nothing of the authors'. The harness did not let it write this file, so the thread saved its report here. Its scripts and outputs are in this folder; every run took one core, under 8 GiB and under 20 minutes.

## Verdict: confirmed with fixes

The computation holds:
- Its own sampler reproduces the stored rows exactly on four stages, and row counts match the run log on all 40.
- 848 rechecked rows and a 15-row panel agree on every field.
- The frozen decision recomputes exactly.
- The parity check and the three controls are confirmed.

The fixes concern what the result may say:
- "No change seen" is mostly forced by empty classes.
- With the classes filled (the referee's extension, a different weighting), the share goes down on 8 of 8 tapes on three arms.
- The check stays a check.
- The controls are not on record in the study folder.

## 1. The parity check (`check1_parity.py`, `check1b_history.py`)

**The set.** On `l94_closed_s15` at birth 300 (the 110 base knots and 300 accepted ones), the set [5, 9, 64, 91, 126, 164] misses exactly the 8 stated words in both Glucose and z3. All six five-name projections are full.

**The parity.** The missed words form an affine set of dimension 3, with groups {5, 9}, {64, 126}, {91}, {164}. That is 8 words where a choice would miss 16, so it is not a choice. Four weight-four checks hold, none in the span of the two two-name equalities, so the least check weight is 4.

**Names and classes.** Names 126 and 164 are upper-born. The set is mixed under D1 and upper-made under D2.

**Which knots make it.**
- Each pair is restored by removing one knot; 44, 70, 21 and 85 such knots exist, 156 distinct in all.
- Four upper knots are needed by every pair: births 47, 109, 140 and 231. None holds a name of the set.
- Irreducible cores have 144 to 210 knots.

**How it formed.** At birth 269 one pair is missed, at birth 275 three pairs (non-affine), and at birth 287 four (affine). The probe found it once in 800,000.

## 2. Other implied knots and the controls (`check2*.py`)

- **Rechecks.** A 15-row panel covering every kind, and 848 rows (every row with three or more pairs, plus a sample of the others), all agree.
- **Three-name sets.** All 374 three-name implied knots found on five stages are written knots.
- **Controls read directly:**
  - the founder fixture: a two-pair choice;
  - J's eight-name set: four pairs, a choice over groups of 2, 2 and 4;
  - {0, 2, 3, 5} on the bare 94 lower: two pairs.
- **Controls found by the registered probe:** the founder set on 5 of 5 seeds, and {0, 2, 3, 5} on the bare lower. J's set is never found, and no eight-name implied knot is found on J at all.
- **The epic's gate** named the supplied 16-to-12 fixture, while the instrument uses the native founder fixture.

## 3. The frozen decision (`check3_decision.py`)

The five verdicts, the counts and every per-tape value match `analysis.json`. The nominal p = 0.035 does not hold: per-tape chances under a within-tape, within-size permutation null range from 0 to 0.97. One law at 9/10 still holds at 0.010 under D1 and 0.024 under D2.

## 4. Overclaims and the D2 lower class (`check4*.py`)

**Near-empty classes.** Under D1, three arms could move at most 1, 1 and 6 tapes. D2 ties on 7 of 8 tapes on two arms. "No change seen" is not evidence of no change.

**D1 with filled classes.** The referee drew probes only from originals and only from upper-born names. This does not replace the frozen rule.
- Closed 94, open 94 and one law at 9/10 go down on 8 of 8 tapes, with null chances of 0.0035, 0.0031 and 0.0026.
- Pooled shares, originals against upper-born:

  | Arm | 6 names | 7 names | 8 names |
  |---|---|---|---|
  | Closed 94 | 17% vs 11% | 30% vs 17% | 34% vs 23% |
  | Open 94 | 29% vs 2% | 43% vs 8% | |
  | One law at 9/10 | 39% vs 6% | 58% vs 13% | |

- Originals carry 8.7 to 15.9 knots each, against 2.1 to 5.1 for upper-born names, which fits an age reading but does not test it.

**D2.**
- The code follows its definition.
- The lower class is small because probes rarely land wholly on originals: 80% to 99.8% of the bare lower's own facts are unchanged on the tapes.
- On the one-law histories D2 uses A466's frozen reading.
- D2 within originals with filled classes is mixed, so D2 stays undecided.

**A single set only gains pairs going up.** Any "does not climb" claim can only be about classes.

**The extremes are the sample's.** The restricted probes found a nine-name, seven-pair fact wholly on upper-born names, and a six-name, six-pair fact wholly on originals.

**On the finding as first written:**
- **(a)** Closed 94 is not level.
- **(b)** The two-choices reading holds for every four-name parity, so it cannot show the parity absent; under the frozen definition the fact is a check.
- **(c)** The extremes are the sample's.
- **(d)** "Does not climb" must be stated as a class comparison.

## Fixes needed

1. Report "no change seen" with where the rule had no power.
2. Add the filled-class D1 result, as a contrast plausibly of knots per name.
3. Replace the nominal p with a calibrated null.
4. Revise points (a) to (d), keeping the check as a check.
5. Record the controls, and reconcile the gate's fixture with the instrument's.
6. State D2's reading on the one-law histories.
7. Commit `analyze.py` with a note that it was written after the freeze.
8. Add the knots that make the check.

## Not checked

- A rerun of all 40 stages; four were reproduced exactly.
- The tapes' provenance and laws.
- About 20,400 rows were not individually rechecked.
- Seed-to-seed variance.
- The age reading against the layer reading.
- The signed classes and B394 statement.
- The coverage estimate.
