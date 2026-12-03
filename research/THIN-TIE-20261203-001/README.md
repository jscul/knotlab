# Thin the tied tower back to strictness, and measure the over-tied one

`THIN-TIE-20261203-001`, on the coordinator's go-ahead of 3 December 2026 (the advisor's direction 1 and the measuring
half of direction 4 after `TIE-EVERY-20261203-001`). An exploratory study of a written thinning rule. Results in
`decision.md`, outputs in `out/`.

## The question

Rule A of TIE-EVERY (the first cover beneath every knot of the 48-knot tied layer, a seven-knot T7-form cover beneath
one special knot) leaves spare knots at height 3 for every placement and labelling. Can dropping spare knots, keeping
every crossing bound and the gate passing, bring it back to a strict stage? And how much spare binding does rule B
(the tied layer beneath every knot; no knot needed at the top at height 4) have?

## The pieces

| Piece | Used | Changed to | Program |
| --- | --- | --- | --- |
| Thinning (written, A352) | Drop the first knot spare at the top whose removal keeps every crossing bound and which the rest does not force; recompute; until strict or stuck | Order by name against a seeded order | `thin.py one name`, `thin.py one 1` |
| Special knots | One representative of each of the 16 rotation classes of the tied layer's knots | The three knots of the class at once | `thin.py class name` |
| Why runs stop | Each spare knot at each end: frees a crossing, or forced by the rest | — | `why.py` |
| What the seven-knot cover adds above | Bound one-per-group triples of layer-2 readings (729), words on the special crossing | — | `extra.py` |
| Margin of rule B | The fewest knots a state with the top's readings equal must break (a totaliser, exact) | The tied layer and P6^4 as controls | `measure.py` |

## Commands

```sh
cd research/THIN-TIE-20261203-001
../../.venv/bin/python -B thin.py one name; ../../.venv/bin/python -B thin.py one 1; ../../.venv/bin/python -B thin.py class name
../../.venv/bin/python -B why.py; ../../.venv/bin/python -B extra.py; ../../.venv/bin/python -B measure.py
```

Each `thin.py` run takes 3 to 10 minutes; the others under a few minutes.
