# How a part can read a closed set of names

**Setting.** The [eight-name law](../../EIGHT-MAKERS-20261211-001/proof/identities.md) in its physical form
([complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)): every birth is a knot on eight letters, its two
paid names and its six fresh names, allowing the words of odd weight and the two constant words. A name is issued by one
knot and paid by at most one later knot; the names not yet paid are the exterior. A word on the exterior is **missing**
when no assignment to the paid names satisfies every knot.

The **closure** of a six *U* is *U* together with every name issued by a birth whose two paid names both lie in the
closure. It is **closed** while no birth has paid one of its names together with a name outside it. Write *k_U* for the
knot that issued *U* (its **root**) and *x*, *y* for the two names *k_U* paid.

**Lemma 1 (two names cut the knots in two).** Let *S* be a closed closure. Every knot that paid a name of *S* paid only
names of *S*, so the knots of *S* and *k_U* meet the other knots only through the names *x* and *y*. For an exterior word
(*s*, *o*), *s* on *S* and *o* outside it, put *A*(*s*) for the pairs (*x*, *y*) with which the knots of *S* and *k_U* can be
satisfied, and *B*(*o*) for those with which all other knots can. Then (*s*, *o*) is missing exactly when *A*(*s*) and
*B*(*o*) are disjoint. So the rest of the part reads *S* only through *A*(*s*), a set of pairs.

**Lemma 2 (four readings at most).** Write *Q*₀ = {00, 11} and *Q*₁ = {01, 10}. Let *P*(*s*) be the words on *U*'s six
names that the knots of *S* allow with *s*. A mixed word of *P*(*s*) of parity *q* lets *k_U* take exactly the pairs of
parity 1 + *q*; the constant word *b*⁶ lets it take *Q*₁ and the pair *bb*. So *A*(*s*) is a union of *Q*₀, *Q*₁, *Q*₁ ∪ {00}
and *Q*₁ ∪ {11}. Every missing word has a fixed parity, so neither *A*(*s*) nor *B*(*o*) is empty when (*s*, *o*) can be
missing, and *A*(*s*) is not everything. Hence a part could read a closed set through at most four classes:
*Q*₀, *Q*₁, *Q*₁ ∪ {00}, *Q*₁ ∪ {11}. The first two are its parity. The other two would read it through "its root can be
constant": that would be the only possible **second kind** for a closed set. The theorem below rules both out.

**Theorem (every closed set is read through one parity bit).** For every closed set *S* of every history of the law,
whatever the order of its births, the part reads *S* only through the parity of *S*'s exterior names: its missing
words have at most two **nonempty** fibers over the words of *S*, one for each parity (the empty fiber can separate words
of equal parity, as the referee showed at the first birth). So no second kind of closed set exists.

**Prior work in the program.** This is a case of the record's theorem
[One parity bit per holder and incident block](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md): at a missing word, the
words a component offers into a holder and the words the holder allows are complementary parity classes, also with
exceptional words present, for every binary relation with K2 whose names sit at one or two holders. Here the holder is
the root knot and the component is the side of *S*. What this study adds is the reading for closed sets and fibers, the
proof written directly for this law, and the search; the theorem was found again here before that record was cited
(advisor, at the close).

*Proof.* Count knots: *m_S* on the side of *S* (the root *k_U* and every knot that paid a name of *S*) and *m_O* on the
other side, *m* = *m_S* + *m_O*. Without constant exceptions every knot asks for odd weight, a linear condition. The side
of *S* is connected through its own paid names (every knot of it paid names issued on that side, back to *k_U*), so with
*x*, *y* and *s* fixed its linear conditions can all be met exactly when *x* + *y* = *m_S* + *p*(*s*), modulo two (the
sum of a connected system's equations is its only dependence). The other side is connected too: every other knot traces
its paid names back to the seed without passing through the side of *S*, since a knot paying a name of *S* would lie on
that side. So it can be met exactly when *x* + *y* = *m_O* + *p*(*o*). A word whose total parity equals *m* is never
missing (the whole connected system is then met with no exception), so every missing word has *p*(*s*) + *p*(*o*) =
*m* + 1. Then the pair class *Q* with *x* + *y* = *m_S* + *p*(*s*) lies in *A*(*s*), and the other class lies in *B*(*o*).
Since a missing word needs *A*(*s*) and *B*(*o*) disjoint, *A*(*s*) is exactly that one class: no constant exception on
either side can add a pair. So whenever *s* has a nonempty fiber, *A*(*s*) is fixed by *p*(*s*), and the fiber
{*o* : *B*(*o*) ∩ *A*(*s*) empty} depends only on *p*(*s*). ∎

The special case where the root paid two names of one six follows also from Lemma 2 directly: the outside then always
allows a whole parity class.

**Consequence.** Every relation the law makes is seen from outside any closed set as one bit, the parity of that set's
unpaid names, whatever happens inside it. The conditions grown along same-six orders
([previous study](../../GROW-INSIDE-20261214-001/decision.md)) are the case where every level is such a set. A relation
read through more than one bit can arise only inside a closure, between sets that are not closed, or under a different
law.

**What this does not cover.** Sets that are not closed (a closure crossed with outside names) and readings inside a
closure (for example, the start's ten-name condition reads its four seed names through "mixed", not their parity,
but that reading is internal to the closure of the seed's six).
