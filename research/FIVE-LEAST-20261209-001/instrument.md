# What is the least grown stage holding the five-name parity kind, and how often do the laws form it?

**Question.** The pinned-parity census found 219 native five-name sets of one kind: a sign of one pair forces the exclusive-or of the other three names, every part free ("a = b, or a ≠ b, forces x ⊕ y ⊕ z"). Their closed causes take 14 to 81 names, and each lies in an attachable pattern of 21 to 89 names. How small can a stage holding the kind be, if the pair rule must be able to grow it one write at a time? And how often does a growing history hold the kind by any cause, at sizes a run can read exactly? [Closures](../STOCK-CLOSURE-20261209-001/decision.md) · [Pinned parities](../PINNED-PARITY-20261209-001/finding.md) · [Lift](../LIFT-KNOT-20261209-001/decision.md)

**The kind's three signed classes** (names a, b, x, y, z; missing words closed under the global flip). [Search](kind_sat.py)
- **eq_same:** a = b forces x ⊕ y ⊕ z = a.
- **eq_opp:** a = b forces x ⊕ y ⊕ z = ¬a (not-all-equal over a, b and x ⊕ y ⊕ z).
- **neq:** a ≠ b forces x ⊕ y ⊕ z = a. (With a and b swapped it forces ¬a, the same class renamed.)

Each misses 8 of 32 words, and every three- and four-name part has all its words.

## Leg 1: the least stage (exact)

**The search.** For each class and each n from 5 to 12, every faithful stage on n names whose names 0 to 4 read exactly the class is enumerated.
- **The encoding** is the parity-stage referee's explicit-solution-set encoding (one variable per three-name set and one per state up to the flip), with S widened to five names. Lex-leader clauses break the swaps of outside names, and the swaps inside S that keep the class: (0, 1), (2, 3), (3, 4) for the eq classes, and (2, 3), (3, 4) for neq.
- **Caps per cell:** 10,000 stages or 30 minutes of solving, read between models (one long solve is not cut). A capped cell is reported as cut. Counts are of stages under the symmetry clauses, not of stages up to renaming.
- **For every stage found** ([check](check.py)):
  - the class by brute force over every state, and faithfulness by brute force;
  - a pair-rule order (the parity-stage study's `orders.py`): from one start knot, each later knot holding a held pair with an old or fresh third, every prefix passing the archived gate. "Grown" in this study means "has a pair-rule order";
  - whether the knots are joined by shared pairs, so that an unordered stage can be read as "in pieces" or "refused by the gate";
  - deletion-minimality (cells of at most 500 stages);
  - the whole stage's forced space.
- **For the fewest-knot ordered stages of each cell** (at most 50), the attachable entrance pairs ([attach](attach_least.py), the parity-attachment study's `attach.py`, the walk-law recurrence theorem's definition). Attachability gives recurrence of the stage's knots under the walk law, so of its eight missed words; it does not give "exactly 24 words with every part free" on later stages.
- **Stop.** eq_same runs to 11 names, eq_opp and neq to 12.

**Controls** ([controls](controls.py)).
- n = 5 must be unsatisfiable.
- **The nulls without symmetry clauses:** eq_same on 9 names, eq_opp and neq on 10, solved with no lex-leader clauses.
- **The symmetry check:** eq_same on 10 names enumerated with no clauses must give exactly the images of the stages found with them, under the outside renamings and the 12 class-keeping renamings of S (23,040 labelled stages expected).
- **Fixed stages:** the closure study's 14-name stage (set {1, 10, 19, 25, 60}, eq_same), a 14-name stage built by hand (the 12-name even stage, then (0, 8, 12) and (0, 12, 13), reading {12, 13, 1, 2, 3}, eq_opp) and the first stage of each least cell must each satisfy the encoding of its own class with its knots fixed and the clauses off, and not the other two.
- **The classes:** every allowed word lies next to a missed word, so "exactly 24 words" is the kind with every four-name part free; each class is closed under the global flip.
- **The reader** must find {0, 1, 2, 3, 4} with its class on the first stage of each least cell, and on the neq stage with names 0 and 1 swapped.

## Leg 2: the native sets, by class and birth (from the records)

For each of the 219 native sets ([native](native.py)), on its history at read 200:
- its signed class (and which pair is a, b);
- its completing birth: the least number of accepted births whose stage reads exactly the set's allowed words. Missing words only grow along a history, so a binary search finds it.

Per law, the classes, the first completing birth per history, and the sets completed per 100 births.

**Limit.** These are the sets still of the kind at read 200 with the pinned pair among names 0 to 99. A set that was of the kind earlier and later lost it is not counted, so first births are upper bounds on first appearance.

## Leg 3: a rate a run could see (sampled)

Grow 10,000 histories per law from the single knot at 9/10 ([sample](sample_rate.py)):
- law A by the one-law chance study's grower; the walk law (stop chance 1/2) by the self-layer study's grower;
- seeds 2,000,000 onward for law A and 3,000,000 onward for the walk law; each to 60 births, stalled histories kept and reported apart.

**The reader** (the advisor's design). The allowed states are kept as a list along the history: a fresh name doubles the states where its pair differs and extends the others one way; an old third removes the states where its three names are equal. Reads at births 20, 40 and 60; a read with more than 10⁶ states is recorded as unread. For each pair and relation, the triples whose exclusive-or with a is constant on the states with that relation are candidates (prefiltered on 192 states, then checked on all). A candidate set counts as the kind only if its allowed words are exactly one class's 24, read with (a, b) in either order for neq. Candidates that are not the kind are counted.

**Reported.** Per law and read, separately for growing and stalled histories: histories read, histories with the kind, the one-sided 95% bound when it is zero, and the candidates that are not the kind.

**What it can and cannot see.** Births run about 2.5 to a name, so these reads hold about 10, 20 and 30 names; the earliest native set completes at birth 118. Leg 3 measures whether the kind forms early, at sizes the native census does not reach. A design to 150 births was timed and dropped: the state lists pass 4 × 10⁶ between births 65 and 116 on six stored histories.

## Seen before the freeze (the timing checks)

- **eq_same:** no stage on 9 names or fewer. 32 stages on 10 names, 10 of them with a pair-rule order, the fewest-knot ordered ones with 13 knots and attachable on many pairs. On 11 names, more than 20,000.
- **eq_opp:** none on 10 or fewer. 7,040 on 11 names; 259 of the first 300 have an order, the fewest-knot ordered one among them with 16 knots.
- **neq:** none on 10 or fewer. 7,197 on 11 names; the first found has an order (21 knots).
- **The controls:** both 14-name stages read their stated classes; the exact reader finds the kind on the 10-name stage (two sets), on the closure stage and on the stage built by hand.
- **The native sets:** law A 90 neq, 62 eq_same, 60 eq_opp; walk law 4 eq_same, 3 eq_opp. The first completing births by history are 118 to 299 under law A and 180 to 479 under the walk law. The neq pins are all on unheld pairs, and the eq pins on held pairs in 125 of 129.
- **The sample (first reader, defective for half the neq orientations):** 0 of 300 histories per law held the kind at any read up to 80 births and 22 names. The mended reader on 100 histories per law, reads at births 20, 40 and 60: none, with 2,300 to 17,400 candidates that are not the kind per read.
- **The advisor's reader defect** (a neq set whose three-name parity equals the later name of the pair was missed) is mended and controlled.

## Decision

Per class: the least n with a stage, the least n with an ordered stage, the fewest knots, counts, joins, attachable pairs. A "none" from the search is a proof only for complete cells, and is unverified until refereed.

## Frozen predictions (the advisor's, before the run)

| Prediction | Credence |
|---|---:|
| Each null (eq_same ≤ 9, eq_opp ≤ 10, neq ≤ 10) survives a run without the clauses | 0.95 each |
| Least ordered n is 10 / 11 / 11 | 0.97 each (seen) |
| Fewest ordered knots, eq_same: 13 | 0.98 (seen) |
| Fewest ordered knots, eq_opp: 14 or 15 / 16 / ≤ 13 / ≥ 17 | 0.65 / 0.2 / 0.1 / 0.05 |
| Fewest ordered knots, neq: 15 to 18 / ≤ 14 / ≥ 19 | 0.6 / 0.15 / 0.25 |
| The fewest-knot stage has no order (eq_opp / neq) | 0.8 / 0.75 |
| No order exactly when in pieces: all 32 / at least 95% of unordered 11-name stages | 0.95 / 0.75 |
| Fewest-knot ordered stage attachable on some pair | 0.95 each |
| … and on every held pair (eq_opp / neq) | 0.55 / 0.5 |
| Forced dimension 0 on every stage of the three least cells | 0.9 |
| Both 12-name cells cut at the cap | 0.95 |
| A 12-name ordered stage with fewer knots than the 11-name fewest | 0.15 each |
| {2, 3, 4, 9} misses exactly the four words with 2 ≠ 9 and 3 ≠ 4 on all 32 eq_same 10-name stages | 0.85 |
| (0, 1) held on at least 90% of eq_opp 11-name stages | 0.7 |
| A pair knotted with both 0 and 1 on at least 80% of neq 11-name stages | 0.6 |
| The mended reader finds no eq_opp or neq set on any 10-name stage | 0.93 |
| By pinned parity, neq is not law A's commonest class | 0.7 |
| Law A's earliest set (birth 118) is an eq class | 0.65 |
| The walk law's earliest set (birth 180) is eq_same | 0.55 |
| At least one history with the kind under each law (frozen for 40,000; run on 10,000 to 60 births) | 0.55 each |
| None under either law | 0.25 |
| None at the birth-20 read under either law | 0.85 |
| If any: fewer than 100 a law; commonest class eq_same / neq / eq_opp | 0.9; 0.5 / 0.3 / 0.2 |
| If any: none whose cause is a ten-name stage | 0.9 |

The leg-2 predictions were made after the advisor opened four rows of the native timing output, so they are partly informed. The leg-3 predictions were set for the earlier design (40,000 histories per law to 80 births); the sample was resized on the advisor's timing advice before the freeze.

**Compute.** Leg 1 about four core-hours (order checks about 0.2 seconds a stage). Leg 3 about 0.3 seconds a law-A history and 2.2 seconds a walk-law history, about seven core-hours. About an hour of wall time on 16 processes, each capped at 8 GB.
