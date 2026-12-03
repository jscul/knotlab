# Copies tied at each height: proofs

`TIED-COPIES-20261203-001`. Words are the glossary's: a **knot** is read under not-all-equal (no knot's three
distinctions all equal); a **stage** is a set of knots on the distinctions of a tower of height h, three groups of 3^h
distinctions each, read upward through block majorities (TAKE-UP's readings), with a list of **crossings** at each
layer between the bottom and the top (for R^h, the knots of R^j at layer j). A **copy** means, unless said otherwise,
the knots descending from one law of the first cover (the copy of the stage before under that law); at height 2 it is
the set of knots on the three blocks under one knot of height 1. The cover under a knot of height h − 1 is called the
cover beneath that knot. A **split** divides a stage's knots into two nonempty parts.
The rest **does not reach** a part when every state the part allows on its own distinctions extends to a state the
whole stage allows. Revised after the advisor's review before the write-up (`docs/ADVISOR_HIVEMIND.md`, 3 December
2026): the autarky's name, Corollary 4's hypothesis on crossings, Proposition 1's limit, Lemma 6 (from the advisor's
argument for F5) and Proposition 7.

## The readings of "stands apart" (A348)

- **Primary: the paper's notion, one-way, on parts closed under growth.** A part stands apart when the rest never
  restricts it (every state it allows extends to the whole) and it is closed under growth: a set of knots together
  with everything later laid beneath them. Read here on the copies and pairs of copies under the first cover's laws.
  The invariant subspace problem asks for a part the rule never moves out of; relations have no direction, and "the
  rest never restricts it" is the reading that carries over (a part invariant under the limit rule, so closed under
  growth, as the advisor proposed).
- **Second choices.** (a) The same one-way reading on any part, closed under growth or not (Proposition 1 settles it).
  (b) Two-way: neither part restricts the other. (c) The work reading: the need set of a bound crossing is the set of
  knots whose removal alone unbinds it; join knots sharing a need set; the groups of this graph stand apart (the top is
  left out, since in a strict stage its need set is everything).

## Proposition 1: on any part, the gate itself leaves a part standing apart

**Proposition 1.** In every stage the registered gate accepts, the rest of the stage does not reach any single knot: the
whole allows on the knot's three distinctions exactly the six words its own law allows.

*Proof.* The gate accepts only a faithful stage: some state allowed, no distinction frozen, every pair free, and the
triples missing a word are exactly the knots. Allowed states are closed under exchanging 0 and 1 everywhere, so a
triple whose pairs are free misses a set of words closed under complement; a knot misses 000 and 111, and missing any
other complementary pair as well would tie a pair. ∎

So under reading (a), at every height, with any tie or none, a single knot stands apart. For a tower grown by a rule
that keeps every knot as a knot of the next stage (the copying law lays every knot again, COPY-COVER), the stages are
nested and the same holds in the limit: a word on the knot's three distinctions that extends to every finite stage
extends to the whole (compactness, the literature's König argument). For rules that do not keep knots, the limit is
not claimed. *Intuition only:* the gate is a locality condition; in the paper's setting it plays the part of the
finite-dimensional fact that every operator has an eigenvector, the case the paper's construction escapes by going to
the limit. This is why the primary reading asks for parts closed under growth.

## Lemma 2: a part with two private sides imposes nothing outside them (an autarky)

**Lemma 2.** Let S be a part of a stage, and let A and B be disjoint sets of distinctions held by no knot outside S,
such that every knot of S has a member in A and a member in B. Then every state of the distinctions outside A ∪ B
extends to a state S allows.

*Proof.* Put every distinction of A at 1 and every distinction of B at 0. Every knot of S then holds a 1 and a 0, so
its law holds whatever its third member is. ∎

This is an **autarky** in the literature's sense (a partial assignment satisfying every clause it touches; Monien and
Speckenmeyer, 1985, cited from the advisor's memory, unchecked). What it adds here is the reading below.

**Corollary 3.** If S and T = the rest both have two private sides (A, B for S; A′, B′ for T, all four disjoint):
(a) neither restricts the other on the distinctions they share (both allow every state there);
(b) a state of S's distinctions with any values outside A′ ∪ B′ is allowed by the whole exactly when S allows its
part, so a crossing read on such distinctions is bound by the whole exactly when S binds it alone, and its need set
lies in S. This holds also after removing a knot of S, since T keeps its private sides (the advisor).

*Proof.* (a) By Lemma 2 for each side. (b) Extend into T by Lemma 2; set distinctions held by neither part freely. If
the whole binds the crossing, S does; removing a knot of T leaves S, so no knot of T is needed. ∎

## Lemma 6: parts fixed by the first cover, at every height

Every distinction at height h descends from one slot of the first cover R (its first digit, in its group). A knot
**descends from** a law ℓ of R when each of its three members descends from ℓ's slot in its group. Plain towers,
copying, the written substitution, and every tie laid on the blocks of a cover beneath some knot give stages whose
knots each descend from one law of R; a knot on no such blocks need not. The crossings, too, must descend from single
laws (the advisor's point on the draft): true of every crossing list used here.

**Lemma 6.** Let C be a set of R's laws, and suppose the slots no law of C holds can be given two colours so that every
law outside C has two such slots of different colours. Then in every stage of every height whose knots each descend
from one law of R, the rest does not reach the knots descending from C, and every crossing descending from C has its
need set among them.

*Proof.* Give every distinction descending from an outside slot its slot's colour. A knot descending from a law
outside C has members descending from two outside slots of different colours, so it holds a 1 and a 0 whatever the
other distinctions are; the knots descending from C touch no coloured distinction. So every state the C-part allows
extends, and Corollary 3(b)'s argument gives the need sets. ∎

`slots.py` applies this test to every proper part C of the four grown strict classes (exact, finite). The test is
sufficient, not a census: at height 1 `apart.py` finds more two-way splits (P6 6, S6 5, F5 9, C7 7), and three more
P6 splits hold in the plain tower by Proposition 7's argument (the advisor).

| First cover | Least parts the colouring test finds | Splits it finds where neither side reaches the other |
| --- | --- | --- |
| P6 | each of the three pairs (0,3,6)+(0,3,7), (1,4,7)+(1,4,8), (2,5,8)+(2,5,6) | 3 (each pair against the rest) |
| S6 | each of the three pairs (0,3,6)+(0,3,7), (1,4,6)+(1,4,7), (2,5,6)+(2,5,8) | 3 |
| F5 | each single copy | 1 |
| C7 | the copy under (1,4,7) | 0 |

So for every grown strict class, in every stage whose knots each descend from one first-cover law, a part closed under
growth stands apart (primary reading) at every height, whatever ties are laid inside copies' blocks; for P6 and S6 the
pairs stand apart under the two-way and work readings too (this is Corollary 4 of the draft, with the hypothesis the
advisor found missing: the crossings, too, descend from single laws). To end these parts a knot must descend from no
single law: in P6 and S6, its group-0 member descend from one pair's slot and its group-1 member from another's (a
**joining knot**).

## Proposition 7: in the plain tower each copy stands apart

**Proposition 7.** In P6^h and S6^h, for every h ≥ 2, the rest does not reach the knots descending from any one law of
the first cover (the copy of the stage before under that law).

*Proof.* Let S descend from law a and its partner S′ from law b, where a and b share their group-0 and group-1 slots.
S′ is S with a's group-2 slot renamed to b's (both are R^{h−1} under a slot triple). Given a state S allows, give S′'s
distinctions the values of their images in S: S′ holds, and on the shared group-0 and group-1 distinctions the values
agree. The other two pairs are satisfied by Lemma 6's colouring of their private group-0 and group-1 slots, whatever
the group-2 values. ∎

`apart.py` confirms it at height 2 (each copy allows 126 states on its 9 shared distinctions, all extending). A tie
inside the pair breaks the renaming, and the tied copies are then restricted by the rest (five tied samples).

## Proposition 5: a single exchange across copies never stays strict at height 2 (computed)

For P6 at height 2, every exchange of one knot for a triple lying off its own copy's blocks (24,192 exchanges: 3,780
onto another copy's blocks, 20,412 onto no copy's blocks) leaves the losing copy's crossing and the top free
(`exchange.py`; exact SAT readings). Adding a knot to a strict stage without removing one leaves the top bound by the
knots already there, so the added knot is not needed: a tie that is only added never keeps a stage strict.

## Credit

The block-majority readings and the substitution tower are TAKE-UP's; the copying law is COPY-COVER's; the strict
classes P6, S6, F5 and C7 are ONE-HELD's. The F5 argument behind Lemma 6, the missing hypothesis, the limit's hole and
the reading closed under growth are the advisor's (3 December 2026, checked by the thread as stated above).
