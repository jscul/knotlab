# Can growth check one layer up?

`CHECK-ABOVE-20261203-001`, on the coordinator's go-ahead of 3 December 2026 for direction 1 of the advisor's
programme stock-take (`docs/ADVISOR_HIVEMIND.md`, 3 December 2026). An exploratory study, not frozen: one main design
and a second choice of each scaffold. Results in `decision.md`, outputs in `out/`.

## The question

Every growth law so far refuses a birth only by what the stage reads at its own layer (the registered gate,
`HELD-TIE-20261203-001/heldtie.py` 178), and stops by a written reading of the majorities. The advisor proposed a law
that also reads one layer up: **a birth is refused when some state the layer above allows would no longer be realised
below** (no state of the new stage has those readings), and **a layer is finished when the states its readings take
are exactly the states the layer above allows**. Nothing is copied and no layout is written in. Do layers finish by
themselves, end with every knot needed (possibly after thinning), and differ from run to run? Does a second height grow
the same way? The advisor's odds: about 35% for one such layer, 10% for a second height.

At height 2 the layer above is P6 on nine distinctions, which allows 126 states. "Realised" is read exactly: for each
of the 126 states, a SAT call asks for a state of the stage with those block majorities (`above.py`). Finished is then
the same as every crossing bound (P6's states are those breaking none of its knots).

## The design and its pieces (each piece is a scaffold, A355)

| Piece | Main choice | Second choice(s) | Program |
| --- | --- | --- | --- |
| Births | held-pair births (a knot sharing a pair of distinctions with a knot held; A342's rival) | births on one held distinction (A342); any knot of the pool | `grow.py` BIRTH |
| Pool | the 729 triples with one distinction in each group | HELD-TIE's 648 (no (a_i, b_i, c_(i+2))) | POOL |
| Gate at the stage's own layer | the registered gate (`tied.faithful`, read by TAKE-UP's exact reader; every accepted stage read again by the registered code) | none (the check from above alone); the gate with a look-ahead (refuse a birth after which the layer provably cannot finish); the gate with no check from above (the control) | GATE |
| Reading of the check | every realisation counted | a bound k: only realisations with at most k blocks not constant count (k = 0 to 4; `above.Bounded`) | GATE = k0 … k4 |
| Cadence | the gate and the check read after every birth | after every two births, both kept or both refused | CAD |
| Weighting | uniform over the legal births (a refused birth is not proposed again until the stage changes) | a knot off the crossings' blocks with chance q = 0.5, 0.1, or 0 (crossing knots first: a knot off them only when none on them is legal) | Q |
| Founder | (0, 9, 18) (HELD-TIE's) | a pool knot drawn per run; a knot on a crossing's blocks drawn per run | FOUNDER |
| Stop | finished; stuck (no legal birth left); 400 births | — | |
| Thinning | drop a knot, in a seeded order, while the rest binds every crossing and passes the gate | newest first; other seeds (`rethin.py`) | THIN |

Run in this study: 673 growth runs at height 2 (`out/summary.md`), 50 at height 3, about two hours of wall time
with up to 20 processes at once, each under a 4 to 6 GB cap.

What is supplied: P6 as the layer above, the founder (a sample, A347), the pool's names, the weightings, and the
written pieces above. The check from above and the finishing rule are the law under test and are recorded as written
behaviour too (A355), since we wrote them.

## Programs

- `above.py`: the 126 states, the check (one realising state kept per state of P6; only states it breaks are solved
  again), binding, the dead-end certificate, and the bounded check (`Bounded`, every realisation listed).
- `grow.py`: forward growth under the pieces above, thinning, and the readings of a stage (strict; knots needed at the
  top; knots needed for the layer; knots off the crossings; cover classes beneath each crossing).
- `dead.py`: whether a stuck stage can never finish (exact certificate) and the first prefix where that holds.
- `core.py`: a least dead part of a dead prefix (under one order).
- `single.py`: every single knot alone and beside P6² (states realised, certificate, gate).
- `verify.py`: the readings again by a second encoding (majority as "two of three" clauses, Minisat 2.2).
- `height3.py`: the second height beneath a finished height-2 layer (its states by brute force over 2^27).
- `checkbounded.py`: the bounded check at k = 0 against the crossing knots, at k = 9 against SAT.
- `fewknots.py`: how few knots lose a state (the advisor's four knots; sampled triples).
- `margin.py`: realisations left per state along a run; `last_lifts` the advisor's planted-states test.
- `cadence.py`: at a crossing-first stall, whether two births together pass the gate.
- `least.py`: the least binding pair sets (integer program; by size with the gate).
- `layers.py`: what each strict layer is (crossings bound alone, copies and pairs the rest never restricts, groups).
- `iso.py`: the strict layers up to relabelling.
- `rethin.py`: the thinning order (six orders).
- `supplied.py`: the supplied layers and the written substitution beneath each.
- `summ.py`: the summary table (`out/summary.md`).

## Commands

```sh
cd research/CHECK-ABOVE-20261203-001
out/run_batch1.sh; out/run_batch2.sh; out/run_batch3.sh     # height 2, every realisation, crossing knots first, controls
out/run_batch4.sh   # k = 0 rows only (its k >= 1 rows are superseded by batch 4c)
out/run_batch4c.sh; out/run_batch7.sh                         # the bounded check, k = 1 to 4; k = 0 second choices
../../.venv/bin/python -B grow.py any all k0 1 u c r 15 423   # k = 0, founder drawn on a crossing
out/run_batch5.sh   # the second height (5 to 8 minutes a run)
../../.venv/bin/python -B dead.py out/grow_pair_all_gate_c1_qu_*.json   # and the other unbounded arms
../../.venv/bin/python -B single.py; ../../.venv/bin/python -B fewknots.py; ../../.venv/bin/python -B checkbounded.py
../../.venv/bin/python -B least.py sizes 7 8 9 10; ../../.venv/bin/python -B supplied.py
F=$(ls out/grow_*.json | grep -v -E "_dead|_core|_margin|_cadence")
../../.venv/bin/python -B verify.py $F; ../../.venv/bin/python -B layers.py $F; ../../.venv/bin/python -B iso.py $F
../../.venv/bin/python -B rethin.py rethin_crossing_first.json out/grow_*_q0_f_r_20[123].json out/grow_pair_all_gate_c1_qu_f_r_101.json out/grow_pair_all_gate_c1_q0.5_f_r_108.json
../../.venv/bin/python -B rethin.py rethin_bounded.json out/grow_*_k[1-3]_*.json
../../.venv/bin/python -B summ.py > out/summary.md
```

Set aside, kept for the record: `out/superseded_founder_unread/` (a first bounded batch that did not read the founder's
knot) and `out/superseded_lifts_struck_on_refusal/` (a second that struck the realisations of a birth the gate then
refused). One run was stopped before writing its file: the first second-height pilot beneath P6² with the full check
(`out/log_h3_plain.txt`), stopped after 45 minutes with no run done; the second height was then run at k = 0.
