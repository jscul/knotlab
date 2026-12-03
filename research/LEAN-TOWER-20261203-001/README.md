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
| Every prefix of every order of births is faithful under the registered gate | ONE-HELD Theorem 1, steps 1 to 3 | `lawStage_faithful`, from `every_set_faithful` | Stronger: every set of laws of this shape is faithful (the empty set included), for any pattern, any order and any relation among such laws as the proposal. The gate is silent on this shape; `four_meeting_once_refused` shows it refusing a stage of another shape |
| P6^h grows from any one of its laws along an order in which each law shares a distinction with an earlier one; such orders exist | ONE-HELD Theorem 1, steps 3 and 4 | `whole_order`, `can_extend` | Equal, for patterns whose laws are connected by shared slots (P6, Q6, the 27); and a growth inside the tower never stalls before it is whole. The connectivity is needed: the diagonal pattern passes the gate but has isolated founders |
| Each crossing is bound by its own lower copy; the middle crossing triples alone bind each next layer | TWO-STACK `substitution.md`; TAKE-UP Theorem 5; A339's strict reading; `onedist.py`'s strict flag | `crossing_bound_locally`, `next_layer_bound`, `layers_bound`, `top_bound` | Equal, at every layer: under one upper law its own crossing triples alone bind its reading, whatever the values; every crossing at every layer is bound |
| The top takes exactly the six unequal words; the readings take exactly the allowed states of the tower below | TWO-STACK `substitution.md` ("exact image"); TAKE-UP Theorem 5 | `top_bound` with `top_exact`, and `layers_bound` with `layer_exact` | Equal (the lifting lemmas hold for every pattern; the containments discriminate) |
| Every law is needed at the top, at every height | TWO-STACK `substitution.md`; A339 | `law_needed` | Equal, with the record's witness state (top 000; 111 by complement) |
| Held-pair births from one law grow at most its part under shared pairs, 2^h of the 6^h laws | ONE-HELD Theorem 1, step 5 | `pair_growth_same_ab`, `same_ab_pairShares`, `pair_part_proper`, `tower_counts` | Among tower-only held-pair births, the laws reachable from one founder are exactly those with the founder's `A` and `B`, a proper part from height one. For the built pattern, Lean checks totals of 6, 36 and 216 laws with no repeats, and eight laws for each `A` word at height three. The growth type represents laws of this shape; general stages can name other triples, but growth through the record's outside knots was not formalized |
| The second six-law class is strict at every height | ONE-HELD, "A second six-law class" (the referee's proof) | `second_class` | Equal for the displayed representative |
| The record's 27 two-choice patterns of this shape (the masks of the earlier cover catalogue, `FIVE-LAYER-20261201-001/out/covers.json`, with matching `A` and `B`) | ONE-HELD census; COPY-REPAIR's class with an unheld slot, strict through height 3 | `two_choice_towers` | One kernel proof covers all 27 at every height, extending the prior finite result for the class with an unheld slot. In 24 (6 presentations of P6's class, 18 of the second class) growth holds every input of the reading. In the other 3 a `C` slot is held by no law, and the top reading uses values the grown stage does not supply: either value of an unheld distinction can change the top (the referee: 16 of 70 allowed held states give two tops). Their standing under A339's grown-stage reading is open |

Not covered here: ONE-HELD's Lemma 1 and Theorem 2 (see `LEAN-REFUSE-20261203-001`), its "every open pattern grows"
(which needs a hypothesis, `docs/CORRECTIONS.md`, 3 December) and its five- and seven-law classes;
TAKE-UP's Theorems 3, 5 and 6 for T7, which is not of this shape; the copying and self-cover rules.

## Choices made in the formalization

| Choice | Record | Lean | Effect |
| --- | --- | --- | --- |
| The gate | `read_law_sat` reads words by sampling 64 solver states and asking the solver for the rest | `GFaithful` on any stage (and `Faithful` for this shape): the same five conditions read exactly from the set of allowed states | Same verdicts; the code's sampling only speeds it up |
| States | Assignments to the held distinctions | Assignments to every distinction | Restriction to held distinctions preserves the gate. For 24 of the 27 patterns it also determines the reading; for the other 3 the reading uses unconstrained inputs supplied in addition to the held state |
| Distinction names | New distinctions named next, as numbers | Named by their group and word | A renaming; births and stages are the same |
| Order of births | Breadth-first in the runs; the proof covers every connected order | Every order (`Grown`), any proposal for faithfulness | Covers the record's |
| The reading | Blocks agree in all but the last slot, read by majority layer by layer | `up`, `layer` | Equal; `layer_eq_readTop` gives the same readings from the top down |

No scaffold is added for the built tower and the second class: the pattern, its tower and the reading are the record's,
the start is any law of the tower and the order any order connected by shared distinctions. For the 3 patterns with
an unheld slot the reading inherits the record's convention of reading every slot, which supplies majority inputs no
grown law holds (the referee's fix 1).

## Commands

```sh
cd publication/knotlab/lean && python3 check.py
```

It compiles each kernel and prints the axioms its main theorems use. `TowerKernel.lean` takes about 30 seconds,
most of it the finite check that all 27 two-choice patterns bind their top.

## Referee

`referee-R1/report.md` (3 December 2026): **confirmed with fixes, no Block**. All 86 theorems compile on the standard
axioms; the statements match the records for the built tower and the second class at every height. Its seven fixes
(Narrowing or wording) are folded in above, in `decision.md`, in A339, A342, the G18 row and lesson 12.3, with the
corrections logged in `docs/CORRECTIONS.md`; its fix 7 narrows ONE-HELD's paragraph "Every open pattern grows at every
height".
