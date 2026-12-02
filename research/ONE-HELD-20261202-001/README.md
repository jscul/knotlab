# Births on one held distinction against births on a held pair, on the built strict tower

`ONE-HELD-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 1 after TAKE-UP;
G18). An exploratory study, not frozen. Results in `decision.md`, proofs in `proof.md`.

## The question

Is the obstacle to a strict two-layer stage the proposal (births reuse a held pair) rather than the gate? Under the
registered gate, let a birth reuse one distinction an existing knot holds, and try to grow the built strict tower
(TWO-STACK's six-law stock-take pattern P6 substituted into itself) from one knot. T7's tower is the control.

## Choices (scaffolds)

| Choice | Used | Tested against | About |
| --- | --- | --- | --- |
| The proposal | One held distinction, the other two old or the next new ones | A held pair (the registered rule) | The question itself |
| The pattern | P6 (the built tower) | T7; two relabelled deletions of P6; TWO-STACK's 24- and 27-knot carriers; every five- to eight-law pattern with one slot per group that holds all nine slots, is faithful and binds its top (`patterns.py`, `patterns8.py`) | The tower comes from P6's strictness |
| The order | Breadth-first by shared distinctions | Random orders of the same kind (`orders.py random`); the proof covers every such order | The model (proved) |
| The weighting for rates | W_one(b) (a held distinction uniformly, two draws old with chance b) and W_pair(b) | The first-layer event only (`onelayer.py`) | A first number, not a tower rate |

## Commands

```sh
cd research/ONE-HELD-20261202-001
for p in P6 T7 P6-0 P6-3; do for h in 1 2 3; do ../../.venv/bin/python -B onedist.py $p $h; done; done
../../.venv/bin/python -B onedist.py P6 4
../../.venv/bin/python -B orders.py weight; ../../.venv/bin/python -B orders.py random 20
../../.venv/bin/python -B bridges.py; ../../.venv/bin/python -B bridges.py 3
../../.venv/bin/python -B patterns.py
../../.venv/bin/python -B onelayer.py 200000
```
