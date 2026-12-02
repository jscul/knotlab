# A third layer under the pair rule that breaks every self-forcing set

`LEAN-THIRD-20261202-001`, on the coordinator's go-ahead of 2 December 2026 (the advisor's direction 1 after
`PAIR-TOWER-20261202-001`). An exploratory check, not frozen.

## Words used here

A **self-forcing set** is a set of laws each of which the others in the set force. No birth order can complete one:
the faithfulness gate refuses the stage before its last law is born. The union of self-forcing sets is self-forcing,
so peeling away laws not forced by the rest finds the largest one, the **core** (`core.py`). The three readings of
"every law needed" are A339's: **joint**, **layered** and **strict**.

## What is done

- **Removal one law at a time is invalid** (`third.py`'s `run`, `third2.py`, outputs in `out/invalid/`; `third.py`'s `Reader` is used throughout). Removing a
  single member of an intact self-forcing set breaks faithfulness: the others still force it. The retained first
  attempt tested against too few absent laws; the registered gate on sampled prefixes caught it (4 to 6 of 16 passed),
  and its outputs are not used.
- **Removal in groups** (`third3.py`). From the 343-law height-3 tower stage, repeatedly find an inclusion-minimal
  self-forcing set in the core. Remove a pair, or failing that a triple, of its laws such that the kept laws force none of them;
  forcing only weakens as laws go, so earlier removals stay unforced. Each removal keeps all 81 distinctions held and
  one of these search conditions: 'crossings' (all 49 first and 7 second crossing triples and the top bound) or
  'joint' (the top bound, and every reading at both middle layers in some bound crossing triple). These are search
  conditions, not A339's readings: neither coverage nor kept crossings alone meets an A339 test of each law's need. Then the backward peel with shared
  pairs gives a birth order, checked forwards with the fast gate and with the registered gate (`verify3.py`: every
  prefix). Seeds 0 to 3 in each reading; up to 2,000 groups tried per step.
- **Growth inside the stage** (`forward.py`): from a seeded founder, add laws of the 343 that share a pair with a placed
  law while the stage stays faithful; read the result. Eleven saved runs, six with random priorities and five preferring
  to complete a cover.
- **Relabelled covers** (`relabel.py`): each cover's use of a shared block's members relabelled per (parent word,
  group). Heights 2 (40 seeds) and 3 (40 seeds): whole-stage faithfulness (registered), forced laws, core, growth,
  needed laws. At height 3 the crossing count in those outputs uses the unrelabelled positions and is not meaningful.
  The faithfulness result does not depend on it.
- **Lean starts** (`lean.py`), as the coordinator asked: three-layer pools built on the PAIR-TOWER referee's 35- and
  40-law two-layer stages (`spare_witness.json`): 'upper' (the lean stage as the upper two layers, a full T7 cover under
  each of its laws), 'lower' (T7 at the top, the lean stage under each top law) and 'both'. An unfaithful pool is
  replaced by its closure. Then `third3.py`'s group removal from the pool (modes joint and top, seeds 0 to 3).
- **Shedding spare laws** (`minimize.py`): from a grown stage, remove one at a time a law the top does not need, while
  the rest does not force it, all 81 distinctions stay held, every middle reading stays in a bound crossing triple and
  the rest stays connected by shared pairs; then a birth order again. `why_spare.py` says what keeps each law still
  spare at the end.
- **The layered form on the lean pools** (`lean_layered.py`): every crossing triple the pool binds is kept bound while
  laws go in groups (third3's removal with that set of crossings as the condition); 'upper' pools of the 35- and 40-law
  stages and the 40-law stage's 'lower' pool, seeds 0 to 7. Then pruning in mode 'keep' (`minimize.py ... keep
  [groups]`): a law may go when every crossing bound in the input stays bound. `needs.py` counts what each law is needed
  for, `why_keep.py` says why each law needed for nothing stays, and `layered_check.py` asks whether the bound crossings
  alone, with only not-all-equal imposed on them, bind the layer above and the top.
- **The advisor's 17-law recursion candidate** (`rec17.py`), for direction 3.
- **Rates under the registered census code** (`census_rates.py`, background): GROW-COUNT's own `grow` loop (World,
  legal, faithful imported; the same random calls and seed formula) to 80 knots. 30 seeds per bias, read every tenth
  knot. Seeds 0 to 9 must reproduce the census's recorded final stages.

## Commands

```sh
cd research/LEAN-THIRD-20261202-001
../../.venv/bin/python -B third3.py 1 joint; ../../.venv/bin/python -B verify3.py out/third3_joint_1.json
../../.venv/bin/python -B relabel.py 2 0 40; ../../.venv/bin/python -B relabel.py 3 1 5
../../.venv/bin/python -B forward.py cover 1
../../.venv/bin/python -B lean.py 35; ../../.venv/bin/python -B lean.py 40
../../.venv/bin/python -B minimize.py out/third3_joint_1.json 0; ../../.venv/bin/python -B why_spare.py out/min_third3_joint_1_0.json
../../.venv/bin/python -B lean_layered.py 40; ../../.venv/bin/python -B minimize.py out/lean_layered_40.json:3 0 keep
../../.venv/bin/python -B layered_check.py out/min_lean_layered_40_3_keep_0.json; ../../.venv/bin/python -B why_keep.py out/min_lean_layered_40_3_keep_0.json
../../.venv/bin/python -B verify3.py out/min_lean_layered_40_3_keep_0.json
../../.venv/bin/python -B rec17.py
../../.venv/bin/python -B census_rates.py 0.3 0 6
```
