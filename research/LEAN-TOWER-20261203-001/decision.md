# The strict tower proofs, machine-checked: decision

`LEAN-TOWER-20261203-001` · closed 3 December 2026 · **machine-checked** (Lean 4 kernel); refereed (R1: confirmed with
fixes, no Block; folded in below and logged in `docs/CORRECTIONS.md`).

## Result

The proof that the built strict tower grows from one knot and is strict at every height is accepted by the Lean 4
kernel, with the checked statement matching the record's claims (`README.md` has the table, claim by claim). The
built tower's growth and strictness arguments and the second representative's proof hold under their stated readings.
(The referee found one older paragraph, outside this check, missing a hypothesis: ONE-HELD's "every open pattern grows
at every height" needs a faithful base connected by shared distinctions; logged as a correction.) The file is
[`publication/knotlab/lean/TowerKernel.lean`](../../publication/knotlab/lean/TowerKernel.lean): core Lean 4.32.2,
no `sorry`, every theorem on the standard axioms (`propext`, `Quot.sound`, `Classical.choice`). `python3 check.py` in
that folder compiles it and prints the axioms, in about 30 seconds.

What the kernel checks, at every height, for the built tower (P6 substituted into itself; `built_tower`):

- **Growth.** Every set of its laws passes the registered gate, so the gate keeps every birth of every order. Since the
  pattern's laws are connected by shared slots, from any one law births each sharing a distinction with an earlier law
  list the whole tower, and such a growth never stalls before it is whole.
- **Strictness** (A339's strict reading). Under each upper law, its own crossing triples alone bind its reading,
  whatever the values beneath; every crossing at every layer is bound; the readings take exactly the allowed states of
  the tower below, and the top exactly the six unequal words. Every law is needed at the top.
- **Held pairs.** Among tower-only held-pair births, the laws reachable from one founder are exactly those sharing its
  `A` and `B` distinctions, a proper part from height one.

The same holds for the displayed representative of ONE-HELD's second six-law class (`second_class`). One kernel proof
also covers all 27 patterns of this shape (a law's first two distinctions take the same slot) in which each slot allows
exactly two slots in the third group (`two_choice_towers`), the masks of the earlier cover catalogue; the record
already had the built and second classes at every height, and this extends its finite result for the third. In 24 of
them (6 presentations of P6's class, 18 of the second) growth holds every input of the reading. In the other 3 a slot
is held by no law, and the top reading uses values the grown stage does not supply (the referee: either value of an
unheld distinction can change the top); their standing under A339's grown-stage reading is open.

Three things the check makes plain:
- **The gate is silent on this shape.** Every set of laws of the shape is faithful, whatever the pattern, so on these
  towers the registered gate permits everything and the content is in the strictness, not in the gate. The kernel's
  gate is not idle in general: it refuses the four laws meeting once (`four_meeting_once_refused`), a stage of another
  shape.
- **Strictness in this shape is a count.** Of the 343 patterns with nonempty choices in all three rows, exactly the 27
  in which each slot allows two slots of the third group are strict at height one (computed, `count_check.py`,
  `out/count_check.json`; recounted by the referee, with a short proof): with one choice at some slot the top is free,
  and in a binding pattern precisely the laws of a three-choice row are spare. That the 27 are strict at every height
  is in Lean; the converse at height one is computed, not in Lean. Two Lean controls: the diagonal three-law pattern
  admits an equal top (`one_choice_not_binding`), and with all nine laws no law is needed at height one
  (`all_choices_none_needed`).
- **Shorter than the record's route.** Faithfulness of every part follows from the shape directly, without ONE-HELD's
  Lemma 1 or TAKE-UP's Theorem 3, and binding needs only the pattern's nine-value check.

Not checked: ONE-HELD's Lemma 1 and Theorem 2 (held pairs and the gate exclude each other), its five- and seven-law
classes, TAKE-UP's Theorems 3, 5 and 6 for T7 (another shape), the copying and self-cover rules, growth through outside
knots, and the counts: for the built pattern Lean checks totals of 6, 36 and 216 laws with no repeats and eight laws
for each `A` word at height three, not every height.

## Report

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — the strict tower proofs in Lean | **Status:** Successful | Built tower and second six-law class machine-checked at every height, statement matched; refereed, no Block |
| Local direction — machine-checking the tower line | Continue | Held pairs against the gate (ONE-HELD Theorem 2) and T7's towers remain |
| Broader exploration — growth laws (G18) | Known alternatives | Copying and self-cover rules proved by hand, not checked |
| Long-term goal — G18 Comparing growth laws | Capability gained | The strict-tower rung now rests on a kernel-checked proof; the gate is shown silent on this shape |

The attempt leaves open whether the same holds when the pattern may differ under each upper law (direction 2) and
every result outside this shape.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The gate's refusals as theorems: held pairs against the gate, T7's towers | 2/3 — checks the comparison side | 3/3 — gate on any stage exists | Prove a stage holding the eight-law set refused from a start missing one → ONE-HELD Theorem 2, Lemma 1 and TAKE-UP 3, 5, 6 on T7 checked, or a gap logged | Selected · awaiting go-ahead |
| 2 | Covers free crossing by crossing in this shape | 2/3 — strictness half of a varied tower | 3/3 — witness does not use repetition | Let the pattern depend on the upper law in Lean → strict at every height for any choice, or a counterexample | Alternative · deferred |
| 3 | A lifting rule for the five- and seven-law classes | 2/3 — about even | 2/3 — height 4 is 625 and 2,401 laws | Height 4 deletions → a rule from height h to h + 1 checked, or a spare law | Alternative · deferred |
| 4 | Steps apart on the recorded towers | 2/3 — G18's distance question | 3/3 — breadth-first counts | Steps between distinctions on P6^h, T7^h, the 44- and 190-law stages → P6^h at most 3 steps at every height, or not | Alternative · deferred |
| 5 | The copying and self-cover rules in Lean | 1/3 — mostly bookkeeping | 2/3 — rule records to encode | COPY-COVER's Proposition 2 first → statement matched to `copycover.py` | Alternative · deferred |
| 6 | Leftovers of this file | 1/3 — counts and a converse | 3/3 | Counts 6^h and 2^h at every height, the converse of the count → done | Alternative · deferred |

The directions are the advisor's (Fable 5.2, at extra-high effort, reading the Lean file and the records), with these
checks against the code and records:
- **1.** Its first step is begun: `GFaithful` reads any stage and refuses one (added after the advisor's point that the
  first version's gate could not fail). Rated as the advisor rated it; it extends the owner's request to the other
  proved headline of the line.
- **2.** Checked by reading `law_needed`: its witness and `crossing_bound_locally` use only that each crossing has two
  choices, so a varied tower is likely strict. This is the strictness half of the sibling study's question (a small
  change at each height); whether a law produces the variation is its other half.
- **3, 4.** Unchanged; the advisor's "at most 3 steps" for P6^h is by hand and not checked here.
- **5.** Agreed: the rules' content is bookkeeping, and the records already say so.
- **6.** Agreed; the converse is computed at height one (343 patterns, `count_check.py`), not in Lean.
- The advisor's "only the representatives of the 27 are proved" was wrong: `two_choice_towers` covers each pattern
  directly.

**Corrections:** two, both Narrowing, from the referee (logged 3 December): this study's own summaries worded beyond
the Lean file in places (the 3 patterns with an unheld slot, the counts, the controls, the connectivity hypothesis,
credit for the 27), and ONE-HELD's paragraph "Every open pattern grows at every height" lacked the hypothesis of a
faithful base connected by shared distinctions. No Block.
**Goals:** G18, a checkpoint row: the strict-tower rung now rests on a machine-checked proof.
**Assumptions:** A342 and A339, history lines (the proposal's growth and gate clauses, and the strict reading,
machine-checked; the 3 unheld-slot patterns left open under A339). No new entry.
**Scaffolds:** none added for the built tower and the second class: the pattern, its tower, the reading and the gate are
the record's; the start is any law and the order any connected order. The 3 patterns with an unheld slot inherit the
record's convention of reading every slot, which supplies majority inputs no grown law holds; their result is about
that convention until A339 decides it.

Advisor: consulted once at the close (statement match and directions; logged in `docs/ADVISOR_HIVEMIND.md`). Its
file readings were upheld by the thread's checks and by the referee; its points on the gate's negative control, the
local form of binding, the exact held-pair part and the counts were acted on before the commit. Its "only the
representatives are proved" was wrong.

## Referee

`referee-R1/report.md`: **confirmed with fixes, no Block**. It compiled the file and queried all 86 theorems' axioms
(standard only), checked each definition against `read_law_sat`, `onedist.py`, `controls.py` and the proofs, recounted
the 343 patterns with a short proof of the count, and found the 27 masks in the earlier cover catalogue. Its seven
fixes are folded in here, in `README.md`, in A339, A342, the G18 row, lesson 12.3 and the knotlab Lean index; fix 7
narrows ONE-HELD's "every open pattern" paragraph. Not run by it: assignments above height one, outside-knot growth,
T7, the copying rules.
