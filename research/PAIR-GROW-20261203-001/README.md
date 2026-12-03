# Grow the tower one pair of crossings at a time

`PAIR-GROW-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for direction 1 after
`CHECK-ABOVE-20261203-001` (the advisor's). An exploratory study, not frozen. Results in `decision.md`, outputs in
`out/`.

## The question

CHECK-ABOVE grew height-2 layers beneath P6 with a check read one layer up; about one run in four reached the stop,
and no second height did (0 of 50; the gate refused every remaining birth first). The layer's crossings fall into
units that bind apart from one another (at height 2, P6's three pairs of crossings sharing two blocks; the rest never
restricts a pair), so a stuck run fails because one unit is stuck. Growing one unit at a time and growing a stuck unit
again should make a whole layer finish whenever each unit can. Does it, at height 2, at a second height (height 3) and
at a third (height 4)? What does the check contribute beside a control with no check?

## The design (`pairgrow.py`) and its pieces (each a scaffold, A357)

| Piece | Used | Second choice |
| --- | --- | --- |
| Unit | the crossings joined by sharing two distinctions (shared-pair components of the layer above) | each crossing alone |
| Pool of a unit | every triple whose first two blocks are those of a crossing of the unit, third block any (its own knots and the knots off the crossings sharing their first two blocks) | the crossing's own 27 knots (single-crossing units) |
| Births | any knot of the current unit's pool, drawn evenly over the legal ones | — |
| Check | k = 0 (each state of the layer above keeps its realisation with every block constant: a fixed list) | none (the control); every realisation counted (one realisation kept per state above; heights 2 and 3) |
| Gate | the registered gate on the whole stage after every birth | — |
| Retry | a unit stuck before its crossings are bound has its knots discarded and is grown again, 20 attempts in all | no retry (one attempt) |
| Order of units | by name | seeded |
| Thinning | passes in a seeded order, dropping a knot while the rest binds every crossing and passes the gate | not run at height 4 (about 40 minutes a pass) |

What is supplied: P6 (a sample, A347), the units, pools, retry, order, stop and thinning (written behaviour). The
layers above at heights 3 and 4 are layers grown here one height lower.

## Commands

```sh
cd research/PAIR-GROW-20261203-001
../../.venv/bin/python -B pairgrow.py 2 P6 0 pair s k0 20 3 1          # the height-2 pilot
for a in "pair s k0 20 30 11" "pair s none 20 30 12" "pair s full 20 30 13" "cross s k0 20 30 14" "pair r k0 20 30 15" \
         "pair s k0 1 30 16" "pair s none 1 30 17" "pair s full 1 30 18"; do set -- $a
  ../../.venv/bin/python -B pairgrow.py 2 P6 0 $1 $2 $3 $4 $5 $6; done        # height 2, up to 2.1 seconds a layer
../../.venv/bin/python -B pairgrow.py 3 out/h2_P6_r0_pair_s_k0_R20_11.json 0 pair s k0 20 1 21   # the first height-3 layer
out/run_h3.sh        # height 3 beneath grown height-2 layers (28 to 1,084 seconds a layer as recorded)
out/run_h4.sh        # height 4 beneath the first grown height-3 layer, each arm cut at one hour
```

The height-2 strict layers' classes: `out/iso_h2.json` (CHECK-ABOVE's `iso.py`). Where the knots spare at the top
lie at height 3: `spare.py out/h3_*.json`. The height-4 control (`out/log_h4_none.txt`) was stopped at one hour before
writing its file; its log is the record.
