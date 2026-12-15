# Results

Engine: the KEPT-CHANGES referee engine (`code/ref_engine.py`); the largest cases rechecked on `code/law3.py`. Outputs in
[results/](results/). Design in [instrument.md](instrument.md).

## Control

[needed_control.json](results/needed_control.json): on the keeper census's histories, seed 80's closure 188 at birth 839
needs six inside births (189, 253, 324, 557, 596, 738), the advisor's six; closure 189 first narrows at birth 738 needing
five; seed 81's closure 148 at birth 1,300 needs six of its 26. At seed 81 the same six follows exactly from the
referee's exhaustive search in SINGLE-KEEPER (the largest of its 8,425 withheld sets that fails has 20 births, so the
loss stands on 26 − 20 = 6), and no superset of a working set fails.

## The census (as corrected by the referee)

200 free histories, 1,600 births each (the four 50-seed files `results/needed_{1,51,101,151}_*_1600.json`; the two-seed
pilot, `results/needed_pilot_seeds1_2_1600.json`, was double-counted in my first summary and is excluded). 2,286 first
narrowings of closures with an inside birth, 960 of them the spent-parent type (not measured), **1,326 measured**. Six hit
the 200-replay cap; the referee resolved them ([report](referee-R1/report.md)).

| Window (births) | Narrowings measured | Mean needed history | Needed 5 or more | Largest | Largest closure (inside births) |
| --- | --- | --- | --- | --- | --- |
| 1–200 | 252 | 1.59 | 8 (3.17%) | 11 | 69 |
| 201–400 | 167 | 1.54 | 9 (5.39%) | 11 | 102 |
| 401–800 | 301 | 1.45 | 12 (3.99%) | 9 | 137 |
| 801–1,600 | 606 | 1.58 | 19 (3.14%) | 15 | 315 |

* **The summaries do not move with the history's length**: mean 1.45 to 1.59 and a share of 3.1 to 5.4% needing five or
  more in every window, while closures grow to 315 inside births. 291 of the 1,326 need no inside birth at all.
* **The largest exceed 8 in every window and do not rise**: 11, 11, 9, 15. The 15 is seed 66, birth 960 (closure issued
  at birth 33), a case my search had capped.
* **Ancestry, not chains.** The 11, 10 and 9 of my top cases count distinct births in the narrowing birth's ancestry
  inside the closure; their longest chains of successive issuers are 7, 8 and 8 (the referee). On `law3.py` each kept set
  leaves the closure narrow ([needed_top_check.json](results/needed_top_check.json)); the referee replayed all three
  literally and found no smaller set narrow, even with the narrowing birth itself allowed to go.
* **Beyond issuance** (the referee's sharper count): in 1,134 of the 1,326 cases the ancestry of the final payment alone
  suffices; 192 need further inside births, at most 3, 3, 3 and 6 more by window (seed 146, birth 1,072: six inside births
  the final payment does not need to exist).

So the advisor's first stop (at most 8 in every window) fails and its second (a largest value rising by window) does not
hold. In this sample the needed history keeps one shape along the history, with a tail of deep ancestries and a few
narrowings that need births beyond their own issuance.

## The advisor's two last items

**Depth is partly forced** (the advisor's check). The search starts at the narrowing birth with its inside ancestors,
which a replay cannot drop; the three largest values were that forced set on one replay each. Of the 42 tail events
needing five or more in my first count, 16 took one replay; the others had smaller sets tested and failing. The tail is
mostly small closures with no outward payment needing most of themselves. The 291 needing none were narrowed from outside.

**Four inside births** ([proof](proof/four_places.md)). A closure that has paid no name outward narrows only after at
least four inside births (L1 and the SELF-ORGANIZE referee's exhaustive table). In the census all 184 such narrowings
need 0 or at least 4, none 1, 2 or 3.

**Levels of nested need** ([levels.json](results/levels.json)). Link a narrowing to an earlier narrowing of a nested
closure whose issuing birth and kept set lie inside its own kept set; level is one plus the deepest linked. Control: seed
80 (keeper stream), closure 188 at birth 839 stands on closure 189's narrowing at 738, level 2.

| Window (births) | Narrowings with a kept set | Level 1 | Level 2 | Level 3 or more |
| --- | --- | --- | --- | --- |
| 1–200 | 218 | 215 | 3 | 0 |
| 201–400 | 129 | 129 | 0 | 0 |
| 401–800 | 218 | 216 | 2 | 0 |
| 801–1,600 | 464 | 452 | 12 | 0 |

One exclusion standing on an earlier nested exclusion occurs (17 times in 200 histories), never two in a row. The
stored kept set is one least set, so a link can be missed.

## What was not run

Histories past 1,600 births; uniform legal pairs; a comparison of successive narrowings within one history (the
referee's direction); an exact price of a deep ancestry.
