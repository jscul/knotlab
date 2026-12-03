# Where the gate refuses, machine-checked in Lean 4

`LEAN-REFUSE-20261203-001`, direction 1 of `LEAN-TOWER-20261203-001`, taken on the coordinator's go-ahead of
3 December 2026. The Lean file is
[`publication/knotlab/lean/RefusalKernel.lean`](../../publication/knotlab/lean/RefusalKernel.lean) (core Lean 4.32.2,
no Mathlib, no `sorry`, standard axioms). It repeats `TowerKernel.lean`'s transcription of the registered gate
(`GFaithful`) so that each file checks on its own. Results and the report are in `decision.md`.

## The question

`LEAN-TOWER` checked the positive side: the built tower grows from one knot. The program's comparison rests as much on
the negative side, proved by hand and refereed: for a pair-connected pattern with at least two slots per group,
including T7, some stage is refused in every order of single births reaching its whole tower from height three on, and
births on a held pair cannot join the parts of the others. Does the Lean kernel
accept those proofs, with statements matching the records?

## What is checked

| The record's claim | Where | Lean | Match |
| --- | --- | --- | --- |
| A self-forcing set blocks every order: the stage just before its last law arrives implies that law and is refused | TAKE-UP Lemma 4 at k = 0; ONE-HELD Lemma 1, first bullet | `refused_before_last`, `self_forcing_refused` | The last-law argument for a finite set of laws admitting a common division into three groups, from one founder, under any proposal. The file assumes that every omitted law's distinctions are still held by the others, which follows from implication for these laws (the referee) |
| No stage containing the eight-law set grows from a faithful start missing a member of that set | ONE-HELD Theorem 2, the parenthesis | `self_forcing_refused_from` (laws of this shape), `self_forcing_refused_any` (arbitrary ambient unsigned triples, the obstructing set still of three-group laws) | Equal for three-group sets, from a start missing a member; the start need not be faithful, and the stages may hold knots of any other shape, such as the record's bridges. A self-forcing set of arbitrary triples cannot be named as the target: the referee's 24-law example is faithful, has no law that fails alone, and admits no common division into three groups |
| The eight laws across two distinctions of each group, K(2, 2, 2), are self-forcing | TAKE-UP Lemma 5 at μ = 2 | `k222_self_forcing` | Checks that every seven of the eight imply the last for sizes (2, 2, 2). Sharpness and the other size triples of Lemma 5 are outside this theorem |
| A pattern joined by shared pairs and holding two slots of each group has, in each group, two laws differing only there | ONE-HELD Theorem 2, first case, first step | `pairs_in_each_group` | Equal |
| Its tower holds K(2, 2, 2) from height 3, so no order of births from one knot under the registered gate grows it, with any proposals | ONE-HELD Theorem 2, first case; TAKE-UP Lemma 6 (a = b = c = 1), Theorem 6 at k = 0 | `tower_holds_k222`, `tower_refused`, `tower_refused_of_connected`, `tower_refused_any` | Equal for orders of single births. The extension from an exact final tower to a containing stage, even with outside knots, was already in the source theorem's parenthesis and its referee's notes. Requiring only the three differing pairs weakens the connected-pattern hypothesis (T7 with (1,5,6) added is not joined by shared pairs and is still refused, the advisor's example) |
| T7's tower is refused from height 3 ("the refusing rule cannot grow S_3"); N7 likewise | TAKE-UP Theorem 6; ONE-HELD Theorem 2 and its decision | `T7_refused`, `N7_refused`, `T7_refused_any`, `N7_refused_any` | Equal, from one knot (of any shape for the `_any` forms); slot lists as `PAIR-TOWER`'s `tower.T7` and `TAKE-UP`'s `controls.PATTERNS['N7']`. From a larger start missing one of the eight, only the general `self_forcing_refused_any` is stated |
| A pattern not joined by shared pairs: held-pair births from one law, using only tower laws, never grow its tower whole, at every height | ONE-HELD Theorem 2, second case | `pair_growth_stays_in_part`, `pair_growth_not_whole` | Narrower in its hypothesis: "not joined by shared pairs" is given as a labeling of the laws, the same on laws sharing a pair, with two labels used; that such a labeling exists exactly when the laws are not joined is not proved in Lean. The conclusion keeps the first letter's part, which suffices for "never whole" |
| Held pairs from one law grow at most its part of the built tower | ONE-HELD Theorem 1, step 5 | `P6_pairs_not_whole` | Weaker here (the first letter's part only, enough for "never whole"); exact, every letter, in `TowerKernel.lean`'s `pair_growth_same_ab` and `same_ab_pairShares` |
| (control) | | `single_law_kept` | The gate keeps a single knot: the refusals are not the gate refusing everything. The record's T7 and T7² kept are not in this file; `TowerKernel.lean` shows the gate keeping every set of another shape |

Not covered: ONE-HELD's Lemma 1, second half (with no self-forcing set some order keeps every prefix), which needs
TAKE-UP's Lemma 3 on general stages; TAKE-UP's Lemma 4 and Theorem 6 for k ≥ 1 (the laying rule's bounded forms) and
Lemma 5's sharpness and other size triples, and Lemma 6's exponents other than (1, 1, 1); TAKE-UP's Theorems 3 and 5
(T7's towers faithful and read layer by layer); the bridge from "not joined by shared pairs" to the labeling.

**Scope: one knot a birth, the gate read after each.** As in the record's orders of births, a growth adds one knot at
a time and the gate reads every stage. Without that, the refusal fails: the eight-law set less two laws with no common
distinction is kept, and so is the whole set (`scope_check.py`, `out/scope_check.json`, computed), so a rule adding two
knots between readings completes it; a gate read once a layer keeps T7's towers (TAKE-UP's Theorem 3 and Corollary).
The original rule already requires one proposed knot and a gate reading after each birth (GROW-COUNT's rule "free";
the guide: "keeping each new knot only while not-all-equal still reads the pattern faithfully"); batching shows why
that requirement matters. The referee measured it on the towers: with at most two new knots per reading T7's tower at
height 3 grows from one knot (171 pairs of held-pair births, `referee-R1/tower_bounds.json`), and N7's needs three; but
any fixed cap b fails at some height, since the tower holds triples across m distinctions of each group (m = 2^⌊h/3⌋
for T7, 3^⌊h/3⌋ for N7) and breaking one such law breaks at least m (two already fails for T7 at height 4). So "no
fixed batch grows every height" is about the model; "refused exactly from height 3" is about the one-knot cadence, an
inherited scaffold now recorded on A342.

## Choices made in the formalization

| Choice | Record | Lean | Effect |
| --- | --- | --- | --- |
| The gate | `read_law_sat` | `GFaithful`, as in `TowerKernel.lean`, repeated word for word | The same; checked by that file's referee. The two files have separate namespaces, so no single Lean statement says one gate keeps P6's tower and refuses T7's |
| Laws | Triples of distinctions, one per group | `Law`: three words, one per group | Every law of a pattern tower has this form |
| Growth | An order of births from one knot, each proposal kept only while the gate reads the stage faithfully | `Grown R t0 l` (any proposal `R`), `GrownFrom R s0 l` (any start), `GrownT R s0 l` (knots of any shape); the theorem names a stage of the growth the gate refuses | Covers every proposal and order of single births |
| The held-pair proposal | A knot on a pair some knot holds, the third distinction old or the next new one | `LPairShares`: the birth holds a pair with some held knot | The same births up to naming |

No scaffold is added; the formalization inherits one proposed knot per reading of the gate (above). The six-to-eight
transition tests a different rule, and T7 at height three distinguishes the two rules on a whole tower.

## Commands

```sh
cd publication/knotlab/lean && python3 check.py
```

## Referee

`referee-R1/report.md` (3 December 2026): **confirmed with fixes, no Block**. All 34 theorems compile on the standard
axioms; the serial refusal is confirmed. Its fixes are folded in above, in `decision.md`, in A342, the G18 rows, lesson
12.3, the guide's summary table and the knotlab Lean index, with the corrections logged in `docs/CORRECTIONS.md`.
