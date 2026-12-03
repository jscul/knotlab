# The strict tower proofs, machine-checked in Lean 4

`LEAN-TOWER-20261203-001`, on the owner's "Yes, let's do it" of 3 December 2026 to the coordinator's offer to
machine-check the all-height tower proofs. The Lean file is
[`publication/knotlab/lean/TowerKernel.lean`](../../publication/knotlab/lean/TowerKernel.lean) (core Lean 4.32.2,
no Mathlib, no `sorry`; every theorem uses only `propext`, `Quot.sound` and `Classical.choice`). Results and the report
are in `decision.md`.

## The question

The published proof that the built strict tower grows from one knot at every height (`ONE-HELD-20261202-001`,
Theorem 1, with the strictness of `TWO-STACK-20261130-001`) was checked by a referee, not by a machine. Does a proof
checker accept it, with the checked statement matching the record's claim? Where the two must differ, say how. A gap
or error found is a correction.

## What is checked

The towers here have three groups of distinctions, `A`, `B` and `C`, each named by a word of `h` letters from
{0, 1, 2}. A pattern `S` lists the allowed letter pairs, and the tower's laws are NAE(A[p], B[p], C[q]) with each
`(p_i, q_i)` allowed (`InTower S h`). `subst_eq` proves this is the pattern substituted into itself `h` times, the
record's definition; `P6_slots` and `Q6_slots` match the two patterns to the record's lists of slots.

`StrictTower S h` bundles the claims below. `strict_tower` proves it for every height and every pattern of this shape
that binds its top, allows exactly two `C` slots for each `A` slot and has its laws connected by shared slots.

| The record's claim | Where | Lean | Match |
| --- | --- | --- | --- |
| Every prefix of every order of births is faithful under the registered gate | ONE-HELD Theorem 1, steps 1 to 3 | `lawStage_faithful`, from `every_set_faithful` | Stronger: every set of laws of this shape is faithful, for any pattern, any order and any relation among such laws as the proposal. The gate is silent on this shape; `four_meeting_once_refused` shows it refusing a stage of another shape |
| P6^h grows from any one of its laws along an order in which each law shares a distinction with an earlier one; such orders exist | ONE-HELD Theorem 1, steps 3 and 4 | `whole_order`, `can_extend` | Equal; and a growth inside the tower never stalls before it is whole |
| Each crossing is bound by its own lower copy; the middle crossing triples alone bind each next layer | TWO-STACK `substitution.md`; TAKE-UP Theorem 5; A339's strict reading; `onedist.py`'s strict flag | `crossing_bound_locally`, `next_layer_bound`, `layers_bound`, `top_bound` | Equal, at every layer: under one upper law its own crossing triples alone bind its reading, whatever the values; every crossing at every layer is bound |
| The top takes exactly the six unequal words; the readings take exactly the allowed states of the tower below | TWO-STACK `substitution.md` ("exact image"); TAKE-UP Theorem 5 | `top_exact`, `layer_exact` | Equal |
| Every law is needed at the top, at every height | TWO-STACK `substitution.md`; A339 | `law_needed` | Equal, with the record's witness state (top 000; 111 by complement) |
| Held-pair births from one law grow at most its part under shared pairs, 2^h of the 6^h laws | ONE-HELD Theorem 1, step 5 | `pair_growth_same_ab`, `same_ab_pairShares`, `pair_part_proper`, `tower_counts` | The part is exactly the laws with the founder's `A` and `B`, proper from height one. The counts 2^h and 6^h are checked, with no repeats, at heights 1 to 3 only. Outside knots cannot be named in this file, so "outside knots do not rescue the strict reading" is not checked |
| The second six-law class is strict at every height | ONE-HELD, "A second six-law class" (the referee's proof) | `second_class` | Equal |
| (not claimed) | | `two_choice_towers` | New: each of the 27 patterns of this shape with two `C` slots for each `A` slot gives such a tower. 24 hold all nine slots (6 in P6's class, 18 in the second class); in the other 3 one `C` slot is held by no law, and the readings include distinctions no law holds (the record has that class strict through height 3 only) |

Not covered: ONE-HELD's Lemma 1 and Theorem 2, its "every open pattern grows" and its five- and seven-law classes;
TAKE-UP's Theorems 3, 5 and 6 for T7, which is not of this shape; the copying and self-cover rules.

## Choices made in the formalization

| Choice | Record | Lean | Effect |
| --- | --- | --- | --- |
| The gate | `read_law_sat` reads words by sampling 64 solver states and asking the solver for the rest | `GFaithful` on any stage (and `Faithful` for this shape): the same five conditions read exactly from the set of allowed states | Same verdicts; the code's sampling only speeds it up |
| States | Assignments to the held distinctions | Assignments to every distinction | Equivalent: distinctions no law holds are unconstrained |
| Distinction names | New distinctions named next, as numbers | Named by their group and word | A renaming; births and stages are the same |
| Order of births | Breadth-first in the runs; the proof covers every connected order | Every order (`Grown`), any proposal for faithfulness | Covers the record's |
| The reading | Blocks agree in all but the last slot, read by majority layer by layer | `up`, `layer` | Equal; `layer_eq_readTop` gives the same readings from the top down |

No scaffold is added: the pattern, its tower and the reading are the record's, the start is any law of the tower and
the order is any order.

## Commands

```sh
cd publication/knotlab/lean && python3 check.py
```

It compiles each kernel and prints the axioms its main theorems use. `TowerKernel.lean` takes about 30 seconds,
most of it the finite check that all 27 two-choice patterns bind their top.
