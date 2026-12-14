# What a closed product shows the rest of the history

Setting as in [the one-bit theorem](../../SECOND-KIND-20261214-001/proof/interface.md): births are knots allowing odd
weight or the two constant words; a **closed set** *S* is a six with every name born from its names alone, never paid
with an outside name; *m_S* and *m_O* count the knots on the two sides of the two names its root paid. Write *p* for
parity modulo two. All three statements are about the missing words of the part holding *S*, with the words of the other
parts fixed to missing ones.

**L1 (a closed set is its own restriction plus one parity).** There are sets *I* of words on *S* and *O* of words on the
rest of the part such that the missing words are exactly the (*s*, *o*) with *s* in *I*, *o* in *O* and
*m_S* + *p*(*s*) + *m_O* + *p*(*o*) = 1. *I* depends only on the knots of *S*'s side, *O* only on the others.

*Convention* (the referee's). Fix the missing words of the other parts first; their parity contributes a constant, which
is folded into *m_O*. Without this, counting every knot while keeping only one part's names can flip the stated parity.

*Proof.* In the theorem's proof, (*s*, *o*) is missing exactly when *A*(*s*) is the class *x* + *y* = *m_S* + *p*(*s*) and
*B*(*o*) is the other class. Put *I* for the *s* whose *A*(*s*) is a single class and *O* for the *o* whose *B*(*o*) is.
A word of *I* with a word of *O* is missing exactly when their classes differ, which is the parity condition. ∎ (This is
the form Codex wrote as *I*(*s*) ∧ *O*(*o*) ∧ [*p*(*s*) ⊕ *p*(*o*) = *c*].)

**L2 (a join adds only a parity).** Let *S*₁, *S*₂ be disjoint closed sets in one part, and let a birth pay *x*₁ in *S*₁
and *x*₂ in *S*₂ with a fresh six *U*. Right after it, a word is missing exactly when its part *s*₁′ on what is left of
*S*₁ is completed inside *I*₁ by both values of *x*₁, its part *w* on the rest (outside *S*₁, before the birth) is
completed inside *O*₁ by both values of *x*₂, its part on *U* is mixed, and its total parity is the required one. The
same holds with the roles of *S*₁ and *S*₂ exchanged. So the join creates no condition between the two histories beyond one
parity.

*Proof.* By the two-completion rule a word (*s*₁′, *w*, *u*) is missing exactly when *u* is mixed and both completions
(*x*₁, *x*₂) = (*a*, *b*) and (1 − *a*, 1 − *b*) with *a* + *b* = 1 + *p*(*u*) were missing. By L1 for *S*₁, a completion is
missing exactly when (*s*₁′, *a*) lies in *I*₁, the rest (*w*, *b*) lies in *O*₁, and the parity holds; the two completions
have the same total parity. Both values of *x*₁ occur, so the condition on *s*₁′ is that (*s*₁′, 0) and (*s*₁′, 1) both lie
in *I*₁, and the condition on the rest no longer mentions *s*₁′. Only the total parity ties them. ∎

**L3 (withdrawn).** The draft said a birth inside a closed set changes no meeting between two names outside it. That is
false. The referee's witness, replayed on both engines ([replay](../results/replay_witness.json)): from the seed pay
(1, 2), (3, 4), (5, 6), (7, 8), (15, 21), (9, 10), (11, 12), (13, 14), (39, 45); the closure of the six 9–14 is still
closed. Then pay (40, 41) or (40, 51), both inside the closure. After (40, 41) all 48 names form one part and 16 meets 27;
after (40, 51) the parts have 6, 16 and 26 names, and 16 and 27, neither descended from the closure, no longer meet. What
the proof missed: the outside predicate *O* is unchanged, but the inside can come to allow a single value of
*m_S* + *p*(*s*), and then the part's total parity fixes the outside's parity and can cut *O* itself. The advisor found a
shorter witness: (1, 2), (3, 9), (4, 10), (5, 6), (27, 28), (29, 33), (30, 34), then (31, 32) against (31, 35); names 7
and 11 meet after the first and not after the second.

**L4 and its corollary (withdrawn).** The draft said a contribution's history reaches only names born from its own names
alone, and that the six of a join carries neither contribution's history. Both are false, by the witness above and by
the next one. The "factor form" they rested on is right for a single crossing between two factors (each side is
projected, the fresh six adds only "mixed" under the total parity), but not as a description of every later split: a
last factor allowing both parities is cut to the part's parity and can divide further, and a birth inside one factor
can keep an old condition on its fresh six ("the four old names mixed, or the new six even"). The referee checked both.

**L5 (no matching pattern; the referee's proof).** Let *S*₁ and *S*₂ be disjoint closed sets, each grown in way *a* or
*b* by births inside its own closure, with names matched within each contribution, and let all four histories then make
the same later births. For no pair of names is legality "exactly when the two ways agree" or "exactly when they differ".

*Proof* ([in full](../referee-R1/no_matching.md)). Write the missing words as *I*(*s*) *O*(*o*) [*p*(*s*) + *p*(*o*) = *h*]
for one closure. Let *m* count the closure's issuing knot and the knots born inside it. The key lemma: if *I* is nonempty
it has a word with *p*(*s*) = *m* modulo two. So for everything outside, a closure is *wide* (both values of *m* + *p*(*s*)
occur) or *narrow* (only 0), and narrow is always the same value. For a pair outside the first closure, legality needs
the inside to offer one value; the two ways of growing it offer nested sets, and which way offers more does not depend on
the second contribution. So switching one contribution moves legality in one direction only, whatever the other did; a
matching pattern would need that direction to reverse. A pair with one name in each closure needs a single-name flip on
each side, a conjunction of two separate conditions. ∎ The referee's search through five births inside one closure
found single parities only where the lemma says.

**What the law does allow: joint control of a later birth** (the referee's witness, replayed on both engines). From the
seed pay (1, 2) and (3, 4), issuing *S*₁ = 9–14 and *S*₂ = 15–20. Grow *S*₁ by (9, 10) then (11, 12) in way A or (11, 21)
in way B, and *S*₂ by (15, 16) then (17, 18) or (17, 33). Join twice, (13, 19) and (14, 20), then make the same births
(5, 6), (7, 8), (57, 63), (51, 52), (53, 54), (55, 75), (56, 81), (45, 46), (47, 48), (49, 99) in all four histories,
each with the same 80 unpaid names under the matching. The birth (50, 105), on a name issued by the first join and one
issued by a birth on the join's names, is legal in AA, AB and BA and not in BB. The referee counts 72 pairs outside both
closures with this pattern at that point, and finds ([literal replay](../referee-R1/literal_second_use.json)) that after
a further common birth (105, 106) the pattern holds for (50, 117), on a fresh name, and that in the AA history taking
(50, 105) rather than its legal rival (50, 100) changes later permissions such as (22, 117).
By L5 such joint control is monotone: each contribution, by narrowing, can only remove permissions.

**Prior work.** [What a common sequence can transmit from separate
predicates](../../PRODUCTIVE-CHOICES-20261214-001/binding/common.md) (another thread, the same day) proves that along a
common sequence each factor depends on at most one original input, that a payment across two factors has a rectangular
truth set, and that a payment within a factor depends on at most one input when an untouched mixed spare of at least
three names remains; without the spare, its algebraic example reads the parity of all the inputs. The referee's witness
is a case where the spare condition fails, and L5 shows that physically such a reading is still monotone, never a parity
of two inputs.

**What follows for the owner's questions** (interpretation). The bit a closed product shows the rest is the plain
parity of its unpaid names. What its inside computes is whether and when it narrows, a one-bit, one-way event, and that
event can change meetings outside it and combine with another product's narrowing in a later birth: an "or" or an "and"
of the two, never whether they agree. A join adds one parity between two products; what happens after it can still
depend on both.

The general statements L1, L2 and L5 are proofs; L5's is the referee's. The checks in [results](../results.md) are
consistency tests on sampled histories, where joint control did not occur.
