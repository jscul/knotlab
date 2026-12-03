# Can births on held pairs make the tie?

`HELD-TIE-20261203-001`, on the coordinator's go-ahead of 3 December 2026 (the advisor's direction 3 after
`TIED-COPIES-20261203-001`). An exploratory study, not frozen; one design. Results in `decision.md`, outputs in `out/`.

## The question

TIED-COPIES found that a tie between copies of P6's tower must be written in: no recorded law laid it. Held-pair births
(a new knot shares a pair of distinctions with a knot already held: the recorded "free" rule, A342's rival) cannot
leave the part closed under sharing two slots (TIED-COPIES' Corollary 4; LEAN-TOWER's "the founder's A and B part").
On P6's height-2 crossings the plain stage falls into nine shared-pair components, so held-pair births reach a whole
layer from one knot only through knots that join components, among them TIED-COPIES' joining knots: the tie. Does
growth by held-pair births under the registered gate make such a tie, and reach a strict, gate-passing layer?

## The design (`heldtie.py`) and its pieces

| Piece | Used | Changed to | Program |
| --- | --- | --- | --- |
| Births | Held-pair births: a knot sharing a pair with a knot held, from the pool | No joining knots in the pool (the control, where it must fail) | `heldtie.py grow` |
| Pool | The 162 triples on crossings' blocks and the 486 joining triples (one distinction per group) | Crossing-block triples only | |
| Cadence | The registered gate read after every birth (A342's recorded cadence) | Read after every two births, both kept or both refused | `heldtie.py grow … 2 …` |
| Proposal weighting W_hp(q) | A joining knot with chance q, else a crossing-block knot, each uniform among those sharing a held pair | q = 0.1 against q uniform over the eligible candidates (at the founder 12 of 21 are joining knots) and q = 0.5 | |
| Stop | Every crossing bound | The first accepted batch that binds the top (the advisor: every later birth is spare) | `… top` |
| Possibility | W_conn: the pool in random order, dropped while every crossing stays bound and the rest stays connected by shared pairs; W_conn_near: the plain stage plus pool knots until connected, plain knots offered first | The advisor's hand-built 48-knot stage, replayed | `heldtie.py conn`, `heldtie.py near`, `replay.py` |
| Next height | The copying law and the written substitution (TIED-COPIES' `height3.py`) | — | `nextheight.py` |

What is supplied: P6's crossings, the pool's names for new distinctions (a weighting on names, not the rule's "old or
the next new one"), the founder (0, 9, 18), the stops and the weightings (A350). The advisor's stage is a sample (A347):
it is tested by being possible under the law, that is, by a legal held-pair growth.

## Commands

```sh
cd research/HELD-TIE-20261203-001
../../.venv/bin/python -B heldtie.py conn cover+join 200 2; ../../.venv/bin/python -B heldtie.py near cover+join 200 3
../../.venv/bin/python -B heldtie.py grow cover+join 1 0.1 30 11; ../../.venv/bin/python -B heldtie.py grow cover+join 2 0.1 30 12
../../.venv/bin/python -B heldtie.py grow cover+join 1 u 15 13; ../../.venv/bin/python -B heldtie.py grow cover+join 2 u 15 14
../../.venv/bin/python -B heldtie.py grow cover 1 u 15 15; ../../.venv/bin/python -B heldtie.py grow cover 2 u 15 16   # control
for c in 1 2; do ../../.venv/bin/python -B heldtie.py grow cover+join $c 0.1 30 2$c top; done
for c in 1 2; do ../../.venv/bin/python -B heldtie.py grow cover+join $c 0.5 30 2$((c+2)) top; done
../../.venv/bin/python -B replay.py; ../../.venv/bin/python -B nextheight.py; ../../.venv/bin/python -B parts.py
```

The `grow` runs take 5 to 30 minutes each (a gate read per proposal); the rest under a minute.
