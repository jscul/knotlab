# Results

All runs use the eight-name law with complete menus (every pair inside a part can meet), on the engine `code/law3.py`
unless marked, under a memory cap. Outputs are in [results/](results/). The proofs are in [proof/joins.md](proof/joins.md).
The counts below are about the sampled histories only. Two statements they seemed to support (L3 as drafted and L4) are
false, by witnesses on hand-chosen legal orders that the samples never produced; see the last section.

## The engine against an independent one

`code/agree.py` replays 100 histories of 60 births (uniform name then partner, seed 1201) on `law3.py` and on the
referee's engine of [KEPT-CHANGES](../KEPT-CHANGES-20261214-001/referee-R1/law.py), written separately (a tree of
parity tables) and validated by its author against physical assignments. The parts agree at all 6,000 stages
([agree_1201_100_60.json](results/agree_1201_100_60.json)).

## Lemmas L1 to L3 by expansion

`code/lemmas.py` on four histories of 800 births: two under uniform name then partner (seeds 611, 612), two under a
weighting that pays two names of one six half the time (seeds 601, 602).

| Check | Cases | Failures |
| --- | --- | --- |
| L1: a closed set's part is its restriction times the rest's, under one parity | 706 | 0 |
| L2: right after a join, each joined set's part is a parity-coupled product with everything else | 78 | 0 |
| L3 as tested: an inside birth divides the names outside only if the closed set separates | 341 | 0 |

These expand the engine's own blocks, so they test the engine's form against itself and could not fail where the form
says "product" (the advisor's point). The L3 check tests a weaker statement than L3 as drafted, which is false.

## Test 1: one contribution changed

Design and prediction in [instrument.md](instrument.md). `code/matched.py`, seed 1101, 100 trials, prefix 20, follow 40
([matched_1101_100.json](results/matched_1101_100.json)):

* 12 trials had no second untouched six in the part and were skipped.
* In 87 of the 88 others the legal pairs differ at some step; one never differs.
* The first difference comes 1 to 26 births after the join (median 3); none is right at the join.
* In all 3,033 steps at which the two partitions differ, they agree once the names descended from *S*₁ are removed.
* 83 drawn pairs were legal in A and not in B, and were skipped.

Pilots before the classification was added: seed 999 (30 trials; 25 differ, 5 skipped) and seed 998 (20 trials; 19
differ, 702 differing steps, all confined to names descended from *S*₁).

## Test 2: two contributions changed, two by two

`code/twobytwo.py` (and `code/twobytwo_ref.py`, the same on the independent engine), 100 trials per row, follow 40.
Names are classed by closure (born from a contribution's own names alone). A pair's four-bit legality pattern over AA,
AB, BA and BB is counted at the end of each trial. "One way alone" is the sum of the *S*₁ and *S*₂ columns.

| Engine | Variation | Follow births | Prefix | Seed | Sets of four | Pairs at the end | Unchanged | One way alone | One-sided gate | Matching | Draws skipped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| law3 | B | uniform | 20 | 1001 | 87 | 2,905,710 | 2,532,478 | 361,076 | 12,156 | 0 | 200 |
| law3 | C | uniform | 20 | 1002 | 82 | 2,868,448 | 2,596,248 | 265,788 | 6,412 | 0 | 62 |
| law3 | B | aimed | 20 | 1003 | 86 | 2,703,384 | 2,150,738 | 512,846 | 39,800 | 0 | 384 |
| law3 | B | uniform | 40 | 1004 | 86 | 5,047,424 | 4,694,552 | 345,272 | 7,600 | 0 | 106 |
| law3 | B | uniform | 10 | 1005 | 87 | 2,001,102 | 1,655,462 | 331,364 | 14,276 | 0 | 290 |
| law3 | C | aimed | 40 | 1006 | 78 | 4,404,310 | 3,774,200 | 603,078 | 27,032 | 0 | 227 |
| independent | B | uniform | 20 | 1001 | 86 | 2,900,966 | 2,546,670 | 342,612 | 11,684 | 0 | 169 |
| independent | C | uniform | 20 | 1002 | 90 | 3,147,558 | 2,813,720 | 325,030 | 8,808 | 0 | 69 |
| independent | B | aimed | 20 | 1003 | 86 | 2,687,490 | 2,173,024 | 475,694 | 38,772 | 0 | 383 |
| independent | B | uniform | 40 | 1004 | 81 | 4,725,428 | 4,355,230 | 362,018 | 8,180 | 0 | 121 |
| independent | B | uniform | 10 | 1005 | 86 | 1,998,634 | 1,642,718 | 338,492 | 17,424 | 0 | 263 |
| independent | C | aimed | 40 | 1006 | 87 | 4,967,482 | 4,326,064 | 610,698 | 30,720 | 0 | 210 |

Variation B pays (*u*₃, *v*₁) for the second inside birth, C pays (*v*₁, *v*₂); "aimed" follow births take a first name
from a closure half the time. The two engines draw different histories from the same seed, because they list a part's
names in different orders.

* **No matching pattern** in any of the 1,022 sets of four histories, at the join or at any of the 40 later births.
* **At the join nothing differs**: every pair has the same legality in all four histories. The design forced this: with
  two births inside and one name paid to the join, neither closure can yet allow a single parity (the referee's search,
  [parity_depth5.json](referee-R1/parity_depth5.json), the advisor's reading).
* **Pairs outside both closures never change** (all rows). Changed pairs always have a name in a closure.
* **In these samples, one-sided gates occur only for pairs with one name in each closure.** On a chosen order a pair
  outside both closures can be legal in three of the four histories (the witnesses below).
* With names classed by descent instead of closure (`CLASSES=descent`, same seeds on `law3`), names descended from both
  contributions, among them the join's own six, are never placed differently in these samples (not in general: see
  the witnesses); 148 of the 4,499 such names in seed 1001
  sat outside the largest part at the end, so this is not because they all stay in one part.

## The referee's independent sample and the witnesses

The referee's own exact engine ([summary](referee-R1/sample_summary.json)) replayed the study's six configurations on
new seeds (8631–8636): 526 sets of four histories, 20,261 stages, 458,683,778 pair checks, no matching pattern and no
pair outside a varied closure changed. A literal census from the two sixes issued by (1, 2) and (3, 4), every common next
birth after ways A/B and A/C, found the same. So under uniform name then partner and the aimed weighting, at these
sizes, neither an outside change nor joint control occurred in about 1,550 sets of four.

Both occur under the law on chosen legal orders (replayed on both engines in
[replay_witness.json](results/replay_witness.json) by `code/replay_witness.py`):

| Witness | Result |
| --- | --- |
| The referee's inside payment: (1,2) (3,4) (5,6) (7,8) (15,21) (9,10) (11,12) (13,14) (39,45), then (40,41) or (40,51) | 16 and 27 meet in one part of 48 names, or are split into parts of 6, 16 and 26 names |
| The advisor's: (1,2) (3,9) (4,10) (5,6) (27,28) (29,33) (30,34), then (31,32) or (31,35) | 7 and 11 meet in one part of 40, or parts of 2, 16 and 22 |
| The referee's four histories (see [the proofs](proof/joins.md)) | (50, 105) legal in AA, AB and BA, not in BB, 80 unpaid names in each |

## What was not run

The rate of joint control under a named weighting at larger sizes (the samples saw none); follow horizons past 40 and
other acceptance rules (the referee notes neither was varied); three contributions on one permission; any law other than
the eight-name law.
