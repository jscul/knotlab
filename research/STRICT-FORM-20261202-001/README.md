# An exact search for the strict form of the tower under the pair rule

`STRICT-FORM-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 2 after
`LEAN-THIRD-20261202-001`). An exploratory check, not frozen.

## The question

A339's strict reading asks of a grown two-layer stage that its middle crossing triples alone bind the top and that
every law is needed at the top. The coordinator's fourth reading (d) lets a law instead be forced by the rest. The pool:
on 27 distinctions in nine blocks of three, the 27 possible laws (one distinction from each block) under each of T7's
seven crossings of blocks, 189 laws; T7's 49-law substitution stage lies in it. Wanted: a stage of the pool that holds
all 27 distinctions, binds all seven crossings, has every law needed at the top (or, under d, forced by the rest), is
faithful under the registered gate, and is connected by shared pairs (the pair rule grows only connected stages). Under
strict, no law is forced by the rest, so every part of a faithful such stage is faithful and every connected order of
it is a legal growth order.

## What was run

- `strict2.py`: a solver over the 189 choices, every condition learned by clauses from failed candidates. The last
  strict checkpoint counts 1,630,363 clause instances through proposal 45,050 at 143.9 seconds, across clause kinds;
  widths were not logged. Stopped (`out/stopped/`).
- `sample2.py`: one-pass deletion endpoints preserving all 27 distinctions and all seven crossings, in a seeded random
  order (also keeping connection). `sample3.py`: one-pass endpoints preserving all 27 distinctions and the top's
  binding. Endpoints are not always least (referee R1). `closure.py`: a stage's forced three-place relations added as knots (reading d).
- `strict3.py`: "needed at the top" written into the solver with one witness state per law (exact). `strict4.py`:
  also connection by shared pairs written in (reachability from one founder law), crossing clauses taken from a state
  breaking the fewest pool laws (MaxSAT), and the kinds of learned clauses counted.
- `strict7.py` (the advisor's direction 1): each crossing bound by the laws under it, written in as 64 fixed clauses
  per crossing, with the witnesses and exact connection (188 steps); four runs, connection and gate on or off. Found the
  44-law strict stage grown from one knot. `check44.py`: an independent check of it (fresh encoding, needed laws, order,
  registered gate on every prefix).
- `strict3l.py`: three layers, the 44-law stage put one layer up with the 27 laws under each of its laws (1,188).
- `out/direct_covers.json`: the 37,800 least direct covers of one crossing (54 of four laws, 324 of five, 8,370 of
  six, 28,728 of seven, 324 of eight), matching ANY-CARRIER's count.

## Commands

```sh
cd research/STRICT-FORM-20261202-001
../../.venv/bin/python -B sample2.py 0 1000; ../../.venv/bin/python -B sample2.py 0 1000 connected
../../.venv/bin/python -B sample3.py 10 2500
../../.venv/bin/python -B closure.py out/sample2_3000.json 3332 3536
../../.venv/bin/python -B strict4.py strict
../../.venv/bin/python -B strict7.py on on; ../../.venv/bin/python -B check44.py out/strict7_on_on.json
../../.venv/bin/python -B strict3l.py
```
