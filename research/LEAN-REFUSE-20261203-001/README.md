# Where the gate refuses, machine-checked in Lean 4

`LEAN-REFUSE-20261203-001`, direction 1 of `LEAN-TOWER-20261203-001`, taken on the coordinator's go-ahead of
3 December 2026. The Lean file is
[`publication/knotlab/lean/RefusalKernel.lean`](../../publication/knotlab/lean/RefusalKernel.lean) (core Lean 4.32.2,
no Mathlib, no `sorry`, standard axioms). It repeats `TowerKernel.lean`'s transcription of the registered gate
(`GFaithful`) so that each file checks on its own. Results and the report are in `decision.md`.

## The question

`LEAN-TOWER` checked the positive side: the built tower grows from one knot. The program's comparison rests as much on
the negative side, proved by hand and refereed: the gate refuses whole towers of patterns joined by shared pairs (T7
among them) from three layers on, and births on a held pair cannot join the parts of the others. Does the Lean kernel
accept those proofs, with statements matching the records?

## What is checked

| The record's claim | Where | Lean | Match |
| --- | --- | --- | --- |
| A self-forcing set blocks every order: the stage just before its last law arrives implies that law and is refused | TAKE-UP Lemma 4 at k = 0; ONE-HELD Lemma 1, first bullet | `refused_before_last`, `self_forcing_refused` | Equal, under any proposal; growth from one knot |
| No stage containing the eight-law set grows from a faithful start missing a member of that set | ONE-HELD Theorem 2, the parenthesis | `self_forcing_refused_from` (laws of this shape), `self_forcing_refused_any` (knots of any shape) | Equal; the start need not be faithful, and the stages may hold knots of any other shape, such as the record's bridges |
| The eight laws across two distinctions of each group, K(2, 2, 2), are self-forcing | TAKE-UP Lemma 5 at μ = 2 | `k222_self_forcing` | Equal for μ = 2; larger μ not checked |
| A pattern joined by shared pairs and holding two slots of each group has, in each group, two laws differing only there | ONE-HELD Theorem 2, first case, first step | `pairs_in_each_group` | Equal |
| Its tower holds K(2, 2, 2) from height 3, so no order of births from one knot under the registered gate grows it, with any proposals | ONE-HELD Theorem 2, first case; TAKE-UP Lemma 6 (a = b = c = 1), Theorem 6 at k = 0 | `tower_holds_k222`, `tower_refused`, `tower_refused_of_connected`, `tower_refused_any` | Equal; stronger in two ways: any stage holding the whole tower is covered, outside knots of any shape included, and `tower_refused` needs only a pair differing in each group, not connection (T7 with (1,5,6) added is not joined by shared pairs and is still refused, the advisor's example) |
| T7's tower is refused from height 3 ("the refusing rule cannot grow S_3"); N7 likewise | TAKE-UP Theorem 6; ONE-HELD Theorem 2 and its decision | `T7_refused`, `N7_refused`, `T7_refused_any`, `N7_refused_any` | Equal, from one knot (of any shape for the `_any` forms); slot lists as `PAIR-TOWER`'s `tower.T7` and `TAKE-UP`'s `controls.PATTERNS['N7']`. From a larger start missing one of the eight, only the general `self_forcing_refused_any` is stated |
| A pattern not joined by shared pairs: held-pair births from one law, using only tower laws, never grow its tower whole, at every height | ONE-HELD Theorem 2, second case | `pair_growth_stays_in_part`, `pair_growth_not_whole` | Narrower in its hypothesis: "not joined by shared pairs" is given as a labeling of the laws, the same on laws sharing a pair, with two labels used; that such a labeling exists exactly when the laws are not joined is not proved in Lean. The conclusion keeps the first letter's part, which suffices for "never whole" |
| Held pairs from one law grow at most its part of the built tower | ONE-HELD Theorem 1, step 5 | `P6_pairs_not_whole` | Weaker here (the first letter's part only, enough for "never whole"); exact, every letter, in `TowerKernel.lean`'s `pair_growth_same_ab` and `same_ab_pairShares` |
| (control) | | `single_law_kept` | The gate keeps a single knot: the refusals are not the gate refusing everything. The record's T7 and T7² kept are not in this file; `TowerKernel.lean` shows the gate keeping every set of another shape |

Not covered: ONE-HELD's Lemma 1, second half (with no self-forcing set some order keeps every prefix), which needs
TAKE-UP's Lemma 3 on general stages; TAKE-UP's Lemma 4 and Theorem 6 for k ≥ 1 (the laying rule's bounded forms) and
Lemmas 5 and 6 beyond μ = 2; TAKE-UP's Theorems 3 and 5 (T7's towers faithful and read layer by layer).

**Scope: one knot a birth, the gate read after each.** As in the record's orders of births, a growth adds one knot at
a time and the gate reads every stage. Without that, the refusal fails: the eight-law set less two laws with no common
distinction is kept, and so is the whole set (`scope_check.py`, `out/scope_check.json`, computed), so a rule adding two
knots between readings completes it; a gate read once a layer keeps T7's towers (TAKE-UP's Theorem 3 and Corollary).
No record sentence was found stating this scope; it is not a correction, since the records say "order of births".

## Choices made in the formalization

| Choice | Record | Lean | Effect |
| --- | --- | --- | --- |
| The gate | `read_law_sat` | `GFaithful`, as in `TowerKernel.lean`, repeated word for word | The same; checked by that file's referee. The two files have separate namespaces, so no single Lean statement says one gate keeps P6's tower and refuses T7's |
| Laws | Triples of distinctions, one per group | `Law`: three words, one per group | Every law of a pattern tower has this form |
| Growth | An order of births from one knot, each proposal kept only while the gate reads the stage faithfully | `Grown R t0 l` (any proposal `R`), `GrownFrom R s0 l` (any start), `GrownT R s0 l` (knots of any shape); the theorem names a stage of the growth the gate refuses | Covers every proposal and order of single births |
| The held-pair proposal | A knot on a pair some knot holds, the third distinction old or the next new one | `LPairShares`: the birth holds a pair with some held knot | The same births up to naming |

No scaffold is added.

## Commands

```sh
cd publication/knotlab/lean && python3 check.py
```
