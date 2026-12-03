# Births on one held distinction against births on a held pair: proofs

`ONE-HELD-20261202-001`. Short proofs assembled from proved results, with their finite inputs computed. Words are the
glossary's; a law is a knot read under not-all-equal. Revised after the advisor's review before freezing
(`docs/ADVISOR_HIVEMIND.md`, 2 December 2026): Lemma 1 and Theorem 2 are its suggestions, step 2 of Theorem 1 cites
the deletion state directly, and the held-pair clause is about whole stages.

## Setting

- **The gate** is the registered one (KNOTS-ALONE's `read_law_sat`). A stage is kept only if it is faithful: it has an
  allowed state, no frozen distinction and no tie, and its three-place bonds are exactly its knots.
- **The proposals.** The registered rule (GROW-COUNT-20261111-001, rule "free") proposes a knot on a pair of
  distinctions some knot holds, its third distinction old or the next new one. The **one-distinction rule** proposes a
  knot on one distinction some knot holds, its other two old or the next new ones, under the same gate.
- **Patterns and towers.** A pattern has laws on three groups of three slots, one slot per group. P^h is the pattern
  substituted into itself h times (TAKE-UP-20261202-001, `controls.stage`), read by block majorities layer by layer.
- **The built tower** (TWO-STACK-20261130-001). P6 is the stock-take pattern (A_i, B_i, C_i), (A_i, B_i, C_(i+1)),
  i mod 3. P6^h has 6^h laws on 3·3^h distinctions, each held by 2^h laws. In the TWO-STACK referee's form its laws are
  NAE(A[p], B[p], C[q]), each letter of q equal to p's letter or its successor. It meets A339's strict reading at every
  height: the middle crossing triples alone bind each next layer, and every law is needed at the top (the TWO-STACK
  referee's `substitution.md`, proved for every height; deletion witnesses computed through height 4).
- **Self-forcing sets.** A nonempty set of laws each implied by the rest of the set (TAKE-UP's 1-robust sets; PAIR-TOWER's
  eight-law sets are examples).

## Lemma 1: the gate's only obstruction (the advisor's)

**Lemma 1.** Let S be a faithful stage (the final stage must be faithful: four individually needed laws on six
distinctions can imply four relations no knot holds, and fail the gate; the referee). Leave aside which proposals are
allowed. S has an order of its laws in which
every prefix is faithful exactly when S holds no self-forcing set. If no law of S is implied by the others, every order
has this property.

*Proof.*
- **If S holds a self-forcing set C,** TAKE-UP's Lemma 4 at k = 0 blocks every order. The prefix just before C's last
  law arrives implies that law, so it is not faithful. This holds whatever the proposals.
- **If S holds none,** remove laws one at a time: S = R_0, R_1, ..., down to one law, where R_i is R_(i−1) less a law
  x_i that R_i does not imply. Such a law exists, or R_(i−1) would be a self-forcing set. Reverse the removals to get an
  order of births.
  - Each prefix is some R_i, and the laws it lacks are x_1, ..., x_i.
  - Each x_j is not implied by R_j, which contains R_i, so R_i does not imply it either.
  - So R_i implies no law of S that it lacks, and by TAKE-UP's Lemma 3 it is faithful.
- **If no law of S is implied by the others,** a prefix that implied a law t it lacks would make S less t imply t. ∎

So under the registered gate the self-forcing sets are the gate's only obstruction. Where no law is implied by the
others, a proposal only has to supply connection. Where some law is implied but no self-forcing set exists, a legal
order exists, but one that is also connected under a given proposal is not shown here (the advisor's check).

## Theorem 1: the built tower grows by one-distinction births

**Theorem 1.** For every h ≥ 1, under the registered gate with one-distinction proposals, P6^h grows from any one of its
laws along any order in which each law shares a distinction with an earlier one, and every prefix is faithful.
Held-pair proposals from one law grow at most that law's part under shared pairs, 2^h of the 6^h laws. So without
knots outside P6^h they never grow it whole.

*Proof.*
1. **P6^h is faithful.** P6 holds one slot per group and is faithful (registered gate, `out/onedist_P6_h1.json`). By
   TAKE-UP's Theorem 3 (its free-group construction and one-position projections), so is P6^h.
2. **No law of P6^h is implied by the others.** For each law (p, q) the TWO-STACK referee gives a state that breaks it
   alone:
   - A[p] = B[p] = 0, and A[s] ≠ B[s] for every other word s;
   - C equal to 1 on the other 2^h − 1 words p allows, and 0 elsewhere.

   Laws (s, ·) with s ≠ p are unequal through A and B. Laws (p, q′) with q′ ≠ q read 0, 0, 1. The law (p, q) reads
   0, 0, 0. So the others allow a state in which (p, q) fails.
3. **Every order of the kind is legal.** By Lemma 1 every prefix of every order is faithful. A law sharing a distinction
   with a held law is a one-distinction proposal: one held distinction, the other two old or new, new ones named next.
4. **Such orders exist.** P6's laws are joined in one cycle, alternately by a single shared distinction and by a shared
   pair: (0,3,6), (2,5,6), (2,5,8), (1,4,8), (1,4,7), (0,3,7), back to (0,3,6). Two laws of P6^h whose words differ in
   one letter, at two P6 laws sharing a slot of group g, hold the same distinction of group g. Change one letter at a
   time.
5. **Held pairs.** A law (p, q) holds the pairs (A[p], B[p]), (A[p], C[q]) and (B[p], C[q]). Only the first is held by
   other laws, those with the same p. So the parts under shared pairs are the 3^h sets of 2^h laws with one p, and
   held-pair births from one law stay inside its part unless they add knots outside P6^h. ∎

**Outside knots do not rescue the strict reading.** Held-pair births can carry a pair from one part to the next through
two outside knots: (A[p], C[q], z) with z new, then (C[q], z, A[p′]). Then they hold every law of P6^h. At height 2
this construction uses 16 outside knots, and every one of the 52 prefixes is faithful (`bridges.py`). 8 suffice at
height 2 and 26 at height 3, since each new part needs an outside birth to bring its first A or B distinction (the
referee). The outside knots are needed for nothing at the specified top, so the stage is not strict.

## Theorem 2: held pairs and the gate exclude each other on whole towers

**Theorem 2.** Let P be a pattern holding at least two slots of each group. (A pattern whose top is bound holds them.)
- If P is connected by shared pairs, then for every h ≥ 3 no order of births from one knot under the registered gate
  grows P^h, with any proposals. Here the gate is the obstacle.
- If P is not, then for every h ≥ 1 held-pair births from one law, using only laws of P^h, never grow P^h whole. Here
  the proposal is the obstacle.

So held-pair births from one knot under the registered gate, using only tower laws, grow no whole tower of one pattern
holding two slots of each group at height 3 or more. (The first case says more: no stage containing the eight-law set
grows from a faithful start missing a member of that set. A start holding the set already escapes it: T7^3 grows from a
supplied 247-law start by 96 held-pair births, the referee. The hypothesis matters too: a pattern on one A slot, two B
and two C slots holding all four laws gives 64 of 64 faithful prefixes at height 3. Neither case covers sub-collections
of a tower, or covers chosen differently under different upper laws, such as STRICT-FORM's 44-law stage.)

*Proof.*
- **Connected by shared pairs.** Take two laws of P with different slots in group g. A path between them by shared pairs
  changes the group-g slot at some step. That step joins two laws sharing the slots of the other two groups: a pair
  differing only in g. So P has such a pair in each group.
  - At h ≥ 3, put the three pairs at three letter positions, one group each, and fix the other letters. The eight words
    choosing one law from each pair hold, in each group, the two distinctions that differ at that group's position.
  - That gives all eight triples across 2 + 2 + 2 distinctions, the complete pattern K(2, 2, 2), which is 1-robust
    (TAKE-UP's Lemma 5) and so a self-forcing set.
  - Lemma 1 blocks every order.
- **Not connected by shared pairs.** Two laws of P^h share distinctions in groups g and g′ exactly when, at every
  position, their letters agree in g and g′: equal, or a pair of P laws sharing those slots. So a path by shared pairs in
  P^h keeps every position inside one part of P, and laws whose first letters lie in different parts are not joined. ∎

**The one-distinction rule escapes only the second case**, and only when the tower holds no self-forcing set. P6 is such
a pattern at every height (Theorem 1, step 2). `patterns.py` counts how the five-, six-, seven- and eight-law patterns
that bind their top fall into these cases.

**A second six-law class is strict at every height.** The class (A_i, B_i, C_j) with j in {6,7}, {6,7}, {6,8} (the
advisor's suggestion; proved by this study's referee, `referee-R1/proof_notes.md`): for fixed p its allowed C words are
a product of two choices per letter, so within it each majority has a third child equal to 0, and taking out q makes
the iterated conjunction 0; the A and B readings also end at 0. Deletion states checked through height 4. The five-law
class (0,3,6), (0,4,7), (0,5,8), (1,3,7), (2,4,6) and the seven-law class are computed strict through height 3 only.

**Every open pattern grows at every height (the referee's), for a faithful base connected by shared distinctions.**
If some group has no two laws differing only there, the
other two slots identify a law of P^h letter by letter. Setting that group to 0, the two identifying distinctions to 0
and every other distinction of their groups to 1 breaks that law alone. So no law of P^h is implied by the others, and
if P is faithful and connected by shared distinctions,
by Lemma 1 every order connected by shared distinctions grows P^h at every height. This proves growth, not strictness.
*Corrected 3 December 2026 (`LEAN-TOWER-20261203-001`'s referee; `docs/CORRECTIONS.md`): the paragraph first lacked
the hypothesis now in its heading and its fourth sentence. Lemma 1 needs the final stage faithful, and "no law implied by the others" does not
give it, since the gate also reads triples no knot holds: the four laws (0,3,6), (1,3,7), (1,4,6), (0,4,7) imply
(1,3,6) and are refused, and adding (2,3,8) and (2,5,8) gives a connected open pattern holding all nine slots with
four extra constrained triples. The census of this study assumed both hypotheses, so its counts stand.*

## What this does not show

- **Supplied.** The pattern P6 and the order are supplied, as in TAKE-UP and PAIR-TOWER. The theorems say the
  one-distinction rule permits the strict tower; they do not say it finds it when births are proposed by a weighting.
  `onelayer.py` measures the first layer under one weighting, and `orders.py weight` gives one order's proposal chance.
- **Not a recorded law.** The one-distinction rule is a rival named here. The meeting rule of the FIVE-LAYER line also
  lets births take a shared distinction, but differs: it gives each birth one loose distinction from each parent, dealt
  once, and lets it take at most one distinction already held twice. P6^2 needs 54 third-or-later holdings against the
  34 that LAY-TWO's Lemma 1 allows (the advisor's count). Its births also hold three old distinctions, and its four
  holders per distinction exceed the meeting rule's starts.
- **Recursion** is not shown: the substitution is supplied, not fed back by growth.
