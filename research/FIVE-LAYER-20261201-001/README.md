# Can births under the meeting rule lay a second layer on five middle triples with larger covers?

`FIVE-LAYER-20261201-001`, on the coordinator's go-ahead of 1 December 2026 (ANY-CARRIER's direction 1, its referee's
#1). An exploratory check, not frozen.

## The case

The ANY-CARRIER referee's proof excludes, under the registered meeting rule, every crossing two-layer carrier with a
direct cover on each middle triple when the minimal middle layer has four triples, or six or more. The one class it
leaves open is the five-triple minimal binding: one class, 324 labelled sets, representative (0,3,6), (0,4,7), (0,5,8),
(1,3,7), (2,4,6) on blocks 0 to 8. Block 0 lies in three triples; blocks 3, 4, 6 and 7 in two; blocks 1, 2, 5 and 8 in
one. Here every triple may carry any minimal direct cover. A carrier with a larger cover contains one with a minimal
cover, so this covers every direct cover.

## What is done

- **The covers** (`covers.py`, `out/covers.json`). All minimal direct covers of one triple, by brute force over subsets
  of the 27 crossing laws up to size 8: 54, 324, 8,370, 28,728 and 324 of sizes 4 to 8, the same counts as
  ANY-CARRIER's two enumerations. Each has a holding vector per block, for example (1,1,3), (1,2,2), (1,2,2) for every
  five-law cover.
- **The search** (`dfs5.py`). Covers are chosen triple by triple in the order (0,3,6), (0,4,7), (1,3,7), (2,4,6),
  (0,5,8). A cover is kept only if it is least under permuting the members of the blocks no earlier cover touches, so
  every carrier is reached up to relabelling. Three necessary conditions of growth with one take per birth prune it.
  C2 holds for any set of laws of a stage grown under the registered rule; C1 for any two or more complete three-place
  laws; C3 for intact covers. Every partial carrier searched has at least four laws:
  - C1, the take count (LAY-TWO Lemma 1, refereed), written per block: sum over blocks of (2 × members used −
    members held once) ≥ 2 × laws + 2, with a block not yet complete bounded by 6 and each cover not yet chosen adding
    at least four laws;
  - C2, the chronology (ANY-CARRIER's referee): the laws can be removed one at a time, each holding at most one
    distinction with three or more holders among the laws left;
  - C3, the seeded blocks (ANY-CARRIER's referee): a four-law cover supplies the first and second holders of both its
    members on two blocks of its own; two covers cannot both seed the same block; and a cover with two blocks seeded by other
    covers cannot bind its triple. C3 is applied to complete carriers, over every choice of seeded blocks.
  Survivors of all three go to LAY-TWO's `roles.py` in its weakest setting (outside laws, any start, FLOOR0).
- **Controls.**
  - C2 holds on all 300 stages grown by the engine from random census starts with random takes (both fresh counts, up
    to eight rounds; 3,944 laws, 2,405 takes) and on 1,500 random sub-collections of them (`ctl_peel.py`,
    `out/ctl_peel.json`).
  - C3 is cross-checked by running a seeded sample of 200 carriers that pass C1 and C2 but fail C3 through `roles.py`
    (uniform over the first 200,000 of the 313,728 failure rows); all 200 are rejected there too. The referee repeats
    it uniformly over all failures and over the survivors.
  - A first z3 formulation of C2 over every cover choice at once did not finish in ten minutes and was stopped; it is
    not part of the record.

## Commands

```sh
cd research/FIVE-LAYER-20261201-001
../../.venv/bin/python -B covers.py
../../.venv/bin/python -B dfs5.py --limit 3600 --roles      # about 30 minutes of search, then the growth check
../../.venv/bin/python -B ctl_peel.py
```
