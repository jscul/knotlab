# A tower among outside knots, and two towers that touch: hand arguments

`TOWER-AMONG-20261203-001`. Short arguments for what the censuses and grids show; the computations are in `out/`. Words
are the glossary's; a law is a knot read under not-all-equal (NAE). The description of the tower's states, Lemma T, the
refused-knot count, the h = 3 predictions, the constant-lift argument for W_AB = F and the two-group rule are the
advisor's (`docs/ADVISOR_HIVEMIND.md`, 3 December 2026), each checked against the runs as stated.

## Setting

- **The tower.** In the TWO-STACK referee's form the laws of P6^h are NAE(A[p], B[p], C[q]) for words p, q of h letters
  (mod 3) with q in the cube of p, cube(p) = {q : each letter q_j is p_j or p_j + 1}, of 2^h words. The second six-law
  class S6 has cubes {0,1}, {0,1}, {0,2} for p = 0, 1, 2 at h = 1, and is substituted the same way.
- **Copies.** P6^(h+1) is P6^h with one more leading letter: the copy under a law (a, b, c) of P6 holds the words whose
  leading letters are a's, b's and c's slots. Two C distinctions of one copy agree in their leading letter.
- **The gate** keeps a stage only if it has an allowed state, no frozen distinction, no tied pair, and its three-place
  bonds are exactly its knots. A refusal for a frozen distinction, a tie or a bond of another shape stays in every larger
  stage; only "a relation of the knot's shape implied and not held" can be healed by a later birth.
- **Outside knots.** A knot that is not a tower law: on three tower distinctions (in the code, a "chord"), on two tower
  distinctions and one distinction held by nothing else (a "pair" knot), or on fewer tower distinctions.

## The tower's states

**Any two cubes share a word** (letter by letter, two two-letter sets out of three letters meet). Hence a state of P6^h
is one of: no p has A[p] = B[p], and C is free; or there is one value v, a non-empty set P of words with
A[p] = B[p] = v, none with A[p] = B[p] = 1 − v, and C = 1 − v on the union of the cubes of P (C free elsewhere). At
h = 1 this gives 64 + 62 = 126 states, the census's count.

Two C words q ≠ q' lie in exactly 2^e common cubes, e the number of equal letters (two choices of p_j where q_j = q'_j,
one where they differ). It is never zero.

## Lemma T (three knots that are never held together)

Let K = NAE(C[q], C[q'], z) stand beside the two laws (A[p], B[p], C[q]) and (A[p], B[p], C[q']). Every state with
A[p] = B[p] = w has C[q] = C[q'] = 1 − w, so z = w. If z is not A[p] or B[p], the triple (A[p], B[p], z) misses the words
001 and 110: a bond of another shape. The three knots are refused together in every stage and every order when z is
neither A[p] nor B[p] (with z = A[p], P6 and (A[0], C[0], C[1]) pass the gate with 100 states, the referee).

Consequences, every height:
1. **A pair knot (C[q], C[q'], o) is refused beside the whole tower** (2^e ≥ 1 common cubes). Computed: the 3 such pair
   knots at h = 1 and the 36 at h = 2 are exactly the pair knots refused; every other pair knot is kept and leaves the
   next layer growable (`census_pair_h1.jsonl`, `census_pair_h2.jsonl`).
2. **During growth** (`census_during_h1.jsonl`, every pair of P6^2's 27 distinctions, the knot proposed when both are
   first held): a C pair is kept exactly when no common cube already has both laws born, and then the later law of each
   of the 2^e common cubes is refused for ever (16 kept with 1 law left unborn, 9 with 2, 11 refused, all as the rule
   says); the 315 other pairs are kept and harmless.
3. **The outside knots refused beside P6^h** are of three kinds: three C members; two C members (z another C or an A or
   B when some common cube's pair differs from it), except the form below; and (A[p], B[p], A[p']) or (A[p], B[p], B[p']) (A[p] = B[p] = v
   forces A[p'] = 1 − v, then B[p'] = v because cubes meet). C(3^h, 3) + [C(3^h, 2) · 2 · 3^h − 2 · 3^h · 2^(h−1)] +
   2 · 3^h · (3^h − 1) = 1 + 12 + 12 = 25 at h = 1 and 84 + 612 + 144 = 840 at h = 2, the census's totals; by groups at
   h = 2: CCC 84, ACC and BCC 306 each, AAB and ABB 72 each (checked).
4. **Knots that cannot be held with the next layer.** A knot (A[p], C[q], C[q']) (or with B[p]) is kept only if p is the
   one common cube, so q and q' are opposite words of cube(p) (differ in every letter): 2 · 3^h · 2^(h−1) knots (6, 36,
   216). One height up the knot sits in one copy, q and q' gain an equal leading letter, and a second common word 2p
   appears (the copy sharing its C block): the triple (A[2p], B[2p], z) has another shape. The grown stage fails the
   gate, so no order and no cadence of births completes the next layer while the knot stands. Computed: exactly these at
   h = 1 and 2 and no others (the censuses); at h = 3 all 216 are kept beside P6^3 and refused beside P6^4 with a bond of
   another shape (`check_h3.py`, `out/h3_break_*.jsonl`). That no other single knot does this at h = 3 rests on 300 other
   chords drawn uniformly (none did); it is not proved.
5. **First come, first kept.** The same knot proposed after the laws that reveal it is refused and the tower completes.
   Checked on every sample whose layer could not be grown (349 at h = 1, 41 at h = 2): with the tower grown first, at
   least one of the same outside knots is refused (`control.py`).
6. **S6.** Its cubes all meet, so the two-tower claims carry over; but C words with letters {1, 2} share no cube, and
   the knots of item 4 exist only for p = 2 with q, q' in {0, 2}: under the copy whose C slot is 2 they share no second
   word one height up and stay harmless. Computed: the census of S6 under each of its six laws gives 2 knots that cannot
   be held with the next layer under five laws and none under the law (2, 5, 8).

## Taking a law's place

Let r be a C word outside cube(p) that agrees with cube(p) on every letter but the last, the last being p's + 2; then
r's bottom block holds two members q1, q2 of cube(p) and r. Add NAE(A[p], B[p], C[r]). Every state with A[p] = B[p] = v
now has all three members of that block equal to 1 − v, and a block's majority is fixed by any two of its members, so
either of the two laws (A[p], B[p], C[q1]), (A[p], B[p], C[q2]) can go. There are 3^h · 2^(h−1) such knots (3, 18, 108).
A word r that leaves the cube at an earlier letter puts one forced member into a block and changes no reading.
Dropping one of the two laws leaves the tower with the one cover beneath that upper word changed to the second six-law
class (its C pairs {a,b}, {a,b}, {b,c}). Computed for every such knot at h = 1, 2, 3: two laws individually spare, and the
stage less one of them strict (every knot needed at the top, every crossing bound) and through the gate, the outside
knot included; at h = 1 and 2 also one height up. That every such mixed tower is strict at every height is not derived
here.

## Two towers that share a group

**Proposition (one shared group never restricts).** Setting a tower's two unshared groups to the constants 0 and 1
satisfies all its laws whatever the shared group holds. So every state of either tower extends to a state of both, for
any roles, any identification and any height; each tower's deletion witnesses extend, every law stays needed at its own
top, and no law is implied by the others, so the two complete under every order of births in which each shares a held distinction, and every cadence.

**Two shared groups.** P6^h's states take every word on (B, C) and on (A, C) (set the third group constant) but not on
(A, B): no two words p may hold A = B = 0 and A = B = 1, since their cubes meet. So one tower restricts the other exactly
when its groups (A, B) are laid on the other's (B, C) or (C, A); with (A, B) on (A, B) neither does. Computed: 4 of 9
role pairs, as the rule says, for P6, S6 and mixed pairs at h = 1 and 2.

**W_AB = F when both read the shared group by the same blocks** (every crossing bound, any roles, height and layer). A
word of W_A is a state of the stage above; its constant lift (every block constant) is a state of A, likewise for B; an
automorphism of the place tree carries blocks to blocks, so the two lifts agree on the shared group and the joint word is
realised. At the top this gives 18 joint words (two NAE words sharing z), and one layer below 2·27² + 6·12² = 2,322
(shared group C in both), 2·18² + 6·15² = 1,998 (A or B in both) and 2·18·27 + 6·15·12 = 2,052 (mixed), from the states of
P6 with a given word on one group (27 or 12 on C, 18 or 15 on A or B); the runs give the same three numbers.

**Different blocks.** Given the readings, every assignment of an A or B group with those readings extends; a C group's
extends only if, for each p with equal A and B readings v, the members of its cube's blocks are 1 − v. So what crosses
beyond the readings is where a C block's minority member sits, and W_AB < F needs the shared group to be C in some tower.
Computed: all 17 configurations with W_AB < F (of 45) have the shared group as C in a tower.
