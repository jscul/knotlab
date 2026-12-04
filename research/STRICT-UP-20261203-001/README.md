# What carries every knot needed up a height?

`STRICT-UP-20261203-001`, on the coordinator's go-ahead of 3 December 2026 (the advisor's direction 1 after
`PAIR-GROW-20261203-001`). An exploratory study, not frozen. Results in `decision.md`, outputs in `out/`.

## The question

PAIR-GROW grew second heights pair by pair beneath its own grown layers; they bound every crossing but were never
strict. The advisor predicted that beneath the plain layer P6² the same law would end strict. Grow height 3 the same
way beneath layers above of different kinds (plain layers of four patterns, the 27-knot least layer, P6² with one knot
added, PAIR-GROW's grown layers), with the bound and the no-check control, report both kinds of tower, and find what
about the layer above decides which.

## Design

PAIR-GROW's law unchanged (`../PAIR-GROW-20261203-001/pairgrow.py`, A357): units of crossings sharing two
distinctions, births on any knot of the unit's pool under the registered gate, the check at k = 0 or none, a stuck unit
regrown up to 20 attempts, thinned in passes. Only the layer above changes (`strictup.py` SOURCE); each is a sample
(A347). Readings per thinned layer: each knot needed at the top, needed for a crossing, or kept only because dropping
it fails the gate (`strictup.kinds`).

## Programs

- `strictup.py`: growth beneath a named layer above, with the readings.
- `subst.py`: the written substitution beneath each supplied layer above.
- `private.py`: the thread's first explanation (units owning their group-0 and group-1 distinctions); withdrawn.
- `completion.py`: the advisor's completion at each crossing of every stored layer above, and where the spare knots of
  every stored thinned layer lie; the group-renaming check.
- `nextup.py`, `completion4.py`: the strict height-3 layers as layers above (units, classes, completions).

## Commands

```sh
cd research/STRICT-UP-20261203-001
out/run.sh                                     # 11 jobs, each cut at one hour; 22 s to 10 min a layer
../../.venv/bin/python -B strictup.py plainplus:P6 k0 3 12; ../../.venv/bin/python -B strictup.py plainplus:P6 k0 3 13
../../.venv/bin/python -B subst.py; ../../.venv/bin/python -B private.py; ../../.venv/bin/python -B completion.py
../../.venv/bin/python -B nextup.py; ../../.venv/bin/python -B completion4.py
```
