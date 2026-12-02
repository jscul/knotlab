# Each knot copies the cover it lies in: proof, and what it hands in

`COPY-COVER-20261202-001`. A proof assembled from proved results (`TAKE-UP-20261202-001`, `ONE-HELD-20261202-001`,
`SELF-COVER-20261202-001`), with its finite inputs computed. Words are the glossary's: a **law** is a knot read under
not-all-equal; a **rule** is a growth rule; a **cover pattern** is a pattern on three groups of three slots, one slot
per group in each law. Revised after the advisor's reviews before freezing and at the close (`docs/ADVISOR_HIVEMIND.md`, 2
December 2026): the connectedness hypothesis, the births, the feedback, Proposition 2 and the withdrawn skip argument,
the hand-in table and the words. Narrowed after the referee (R1, confirmed with fixes, no Block; `docs/CORRECTIONS.md`):
the pair obstruction's premise, the two written rules and the order of births, the superset's conditions, "proper part",
the matching counts and credit.

## The rule

The **copying rule** keeps the registered gate and the one-distinction proposal (ONE-HELD's A342) and a **written
record**, but no written pattern:
- **Block and slot.** Each distinction has a block, named by the distinction it was made from and the round, and a slot
  in it (0, 1 or 2). The founder's three distinctions are slot 0 of three blocks, one per group.
- **New blocks.** At the start of round r every distinction x present moves into its own round-r block, keeping its
  slot. The block's two other slots hold new distinctions, made when a law first needs them, shared by every knot
  holding x.
- **Round 1** lays a first cover R on the founder's three blocks (R contains the slot-0 law, which is the founder).
- **Round r ≥ 2.** Every knot k present at the round's start reads the **cover it lies in**: the laws present whose
  three distinctions lie in k's three blocks, written as triples of slots in k's place order. For each, k lays the law
  holding, in each place, the member of that place's distinction's new block in that slot. k's own slot triple is
  among them, so k lays itself again.

Births are laid in the order read; a law that meets no held distinction waits for a later pass; a birth is kept only if
the gate reads the new stage faithfully; the rule stops at the first refusal.

The rule makes copying a law, which A244 keeps apart from a copier (a pattern the growth makes): a positive here is not
a copier in the glossary's sense, and the owner's note in A244 ("copying would not be a law") already counts against
it as the model.

**Which cover a knot reads** (the advisor). A knot born in round r − 1 reads the cover its parent laid. An older knot
reads the cover it laid itself in round r − 1, since it lies in its own blocks. Either way the cover read was laid in
round r − 1 on blocks of round r − 1.

## Theorem 1: copying a cover lays the substitution tower

Name a distinction by its founder group g and its digits, one per round: the founder's are empty, x's digits gain x's
slot when x moves into its own block, and a new member of x's round-r block in slot s has x's earlier digits followed by
s. Write R^r for the r-fold substitution tower (TAKE-UP's `controls.stage`): the laws are the words of r laws of R, and
the word's distinction in group g has digits the word's slots in g. (This is the group-preserving r-fold direct power of R as a
ternary relation, called in the literature a tensor power of a three-part hypergraph with its parts fixed.)

**Theorem 1.** Let R be a cover pattern containing the founder's law (0, 3, 6) and connected by shared distinctions. If
the gate accepts every birth through round r, then after round r the copying rule holds exactly R^r under the record's naming, and every
knot reads R (in its place order) as the cover it lies in, at every round.

*Proof.* By induction on r. Round 1 lays R on the founder's blocks; every law of R is laid, since R is connected and a
waiting law is laid once a law it shares a distinction with is (without connectedness a law can wait for ever: the
advisor's R = {(0,3,6), (1,4,7)} ends at the founder alone, though nothing is refused). This is R^1. Suppose the stage
after round r is R^r. A knot k is a word w = (ℓ_1, …, ℓ_r); its distinction in group g has digits (ℓ_1[g], …, ℓ_r[g]),
and its round-r block in group g is the set of distinctions sharing the first r − 1 digits. A law w′ of R^r has all
three distinctions in k's three blocks exactly when ℓ′_i[g] = ℓ_i[g] for every i < r and every g, that is, when
ℓ′_i = ℓ_i for i < r (a law of R is fixed by its three slots, one per group). So the cover k lies in is
{(ℓ_1, …, ℓ_{r−1}, ℓ) : ℓ ∈ R}, which reads as R. At the start of round r + 1 each distinction gains its slot as a
digit, so k's distinction in group g becomes the word (ℓ_1[g], …, ℓ_r[g], ℓ_r[g]), the member of its own new block in
slot ℓ_r[g]. Laying R there gives the laws (w, ℓ) for ℓ ∈ R; over all k these are the words of length r + 1. Within a
cover, connectedness again lays every law. ∎

**Not the self-cover rule's births** (the advisor's correction of the draft, the referee's wording). Both rules name the
same completed power when they finish, but by different prefixes. The earlier written substitution retains (w, 0),
where 0 is the founder's law, so the old stage is the words whose last letter is (0, 3, 6). Copying retains
(w, last(w)) from round 2 on, so the old stage is the words whose last two letters are equal. The present `--fixed`
and `--fixed-last` controls also keep each distinction's slot; they are not the earlier rule. The gate tells the two histories apart:
T7 is refused at birth 53 of round 3 here and 86 there, N7 at 92 here and 45 there.

**Which first covers grow (every prefix faithful).** Every prefix is a part of R^r. If R is faithful, connected, and no
law of R^h is implied by the others, R^h is faithful (TAKE-UP's Theorem 3) and each part implies no law it lacks, so
every prefix is faithful (ONE-HELD's Lemma 1, TAKE-UP's Lemma 3); each law meets the knot or an earlier law because R is
connected. This sufficient condition concerns a given target height, or every height if quantified over all of them.
A pattern connected by shared pairs and using at least two slots in every group holds a self-forcing set from round 3,
which the gate refuses under any order (ONE-HELD's Lemma 1 and Theorem 2, first case); T7 and N7 qualify. Without the
slot condition it fails: {(0,3,6),(0,3,7)} is connected by a shared pair, and at every height each law can be broken
alone (the referee's counterexample, already in ONE-HELD's referee notes). If a target has an implied law, putting it
last gives a bad order of that target; applying this to the copying schedule would also need that law outside the
retained starting set and legally deferrable. So "the tower depends only on the class" holds for the final stage, not
for which birth is refused.

## Recursion or repetition

**The mechanism reads its own output.** In round r each knot's births are computed from the cover laid in round r − 1,
read through the written block record (which distinction each was made from, and its slot): no pattern is in the rule,
and a knot whose cover were different would lay something different. Without refusals the completed stages of the
copying rule and the rule that writes R agree, as the same function of the first cover; the order of births can already
differ (for P6, 12 of 30 named round-2 prefixes, the referee).

**The effect is repetition of the first cover.** By Theorem 1, when nothing is refused the stage is R^r, the tower the
rule that writes R makes. Each round's covers are copies of the first, so the content of the tower is fixed by the
first cover. A positive from a told first cover is repetition, with the template moved from the rule into the stage.

## Proposition 2: deletion alone never lays a law the first cover lacks

**Proposition 2.** With refused births left out and the rule going on, every cover read at any round is a part of the
first cover R, and the stage after round r is a part of R^r under the record's naming.

*Proof.* Only k lays on k's three new blocks, so the laws there are a part of the cover k read, with k's distinctions
in the same slots. By induction on the round every cover read is a part of R, and every law laid is a word of laws of R,
a law of R^r. ∎

So a line of descent is a decreasing chain of parts of R: it changes at most |R| − 1 times and then repeats one
pattern. With the same parents, starting stage and record, the written rule proposes a superset of the copying rule's
births, the laws the gate dropped one layer up, and regains few of them (decision.md). Any rule whose only change
between rounds is deletion by the gate (copying in the record's slots, deleting, joining two covers with the same
founder slots and owner naming) lays no law outside R's tower (the advisor's section 3, which this proof covers for the
copying rule). This restricts what can be inherited; it is not a theorem about every rule meeting B338.

**Whether skip can give a strict stage is open.** A proper part of a cover with every law needed does not bind its
crossing on its own (proved), but in the stage a crossing can be bound through laws of other covers: T7 at round 3 lays 49 covers,
26 of which bind alone, and 33 of the 49 crossings are bound in the stage (the advisor's check against
`out/logs/copy_T7_skip_r3.log`). The draft's argument that a skipped run cannot be strict is withdrawn; none of the skip
runs on record is strict (21 at round 3 from nine first covers, 30 at round 2).

**A known mechanism, as an intuition only.** R^r is the r-fold direct product of R, and the copying rule computes it
level by level from the stage through the block record. Parallel substitution (Lindenmayer's rewriting) is an analogy
for a round, with the production read from the previous level rather than written; here copies also share
distinctions, consult stored blocks and pass sequential gate checks. With nothing but deletion by the gate as a change, a line of descent can only lose
laws: heredity without a source of new laws. Self-reproduction by inspecting the product, rather than copying a separate
description, is the case von Neumann's construction avoids (the literature's; recalled, not checked).

## What is handed in

| Piece | Status | Why |
| --- | --- | --- |
| The cover pattern | Moved from the rule to the start | Read from the cover each knot lies in (Theorem 1); everything after round 1 is the first cover's copy, or a part of it under skip (Proposition 2) |
| The first cover | Told, or picked by a weighting | Picked by the gate (W_offer, stopping at the first binding, a stop that reads the majorities the tower is judged by), it is a grown strict class in 18 of 2,000 seeds (17 F5, strict through round 3 computed; 1 S6, strict at every round). Grown by one-distinction births with blocks read from the stage and the number of knots told (W_one), see `decision.md`. Copying with deletion cannot replace it (Proposition 2) |
| The block record: each distinction's block (made from whom) and slot | Not shown removable | The cover a knot lies in is defined by blocks. The slot is how shared members are matched alike; SELF-COVER showed independent random matching fails for P6 (13 of 100 passed, 87 failed), but matching read from the held pairs was not run: for P6 the binding constraint is the pairing across matched blocks, which the laws already hold. That identifies the required relative pairing on supplied blocks; it does not recover the whole history (at height 2, exchanging the two digit positions keeps the power and every retained distinction (i, i) while exchanging the two block histories, the referee). Not shown removable; readable in principle from held pairs for P6, untested |
| The round | Bounded under synchronous rounds | The round enters only as the name of a block; under synchronous rounds the record per distinction is its current block-mates and one of three slots. An unbounded count is needed only without rounds, and then for a permanent table indexed by distinction, slot and a fixed stamp (SELF-COVER, with its referee's qualification) |

## Credit (the referee)

The laying-rule study (TAKE-UP) already proved the power faithful and, if the base binds its majorities, the projection
of allowed states to the preceding layer. The one-distinction study (ONE-HELD) already gave connected-prefix growth and
the four-class results; in each of the four classes some two groups determine each law, which gives growth of the full
law set at every height. The written substitution (SELF-COVER) already generated the same tower. This study adds the
recovery of the next pattern from the recorded stage, its different inclusion of the old stage, and the order-sensitive
deletion comparisons.
