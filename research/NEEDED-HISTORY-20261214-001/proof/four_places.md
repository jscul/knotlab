# A closure with no outward payment narrows only after four inside births

**Statement.** Under the eight-name law, a closure (a six with every name born from births whose inputs both lie in it)
that has made no outward payment is narrow only if it has at least four inside births. Consequently, in the census, a
narrowing of such a closure needs either no inside birth (it was narrowed from outside, by the rest of its part
becoming separate) or at least four.

**Proof.** By L1 of [SELF-ORGANIZE](../../SELF-ORGANIZE-20261214-001/proof/joins.md) (with the referee's parity offset),
the missing words of the closure's part are I(s) O(o) [p(s) + p(o) = h], where I depends only on the knots of the
closure's own births and on which of its names were paid outward. A closure is narrow exactly when I allows a single
value of m + p(s), where m counts its issuing knot and its inside knots (the referee's lemma in
[no_matching.md](../../SELF-ORGANIZE-20261214-001/referee-R1/no_matching.md): a nonempty I always offers the value m,
so narrow means it offers only that one). With no outward payment, I is therefore a function of the closure's inside
births alone, whatever the rest of the history. The referee's exhaustive search
([parity_depth5.json](../../SELF-ORGANIZE-20261214-001/referee-R1/parity_depth5.json)) enumerated every choice of inside
payments up to renaming through five inside births, with and without names paid outward: with no name paid outward, a
single value first occurs at four inside births (key (4, 0)) and never at one, two or three. So a closure with no outward
payment and one to three inside births is never narrow. In the census the needed history of such a closure is the size
of a kept set whose replayed closure still has no outward payment and is narrow; by the above it is 0 or at least 4. ∎

**Check.** All 184 measured narrowings of closures with no outward payment in the 200 free histories need 0 (80 cases)
or at least 4 (73 need four, 22 five, 5 six, and one each seven, nine, ten and eleven); none needs one, two or three
([levels.json](../results/levels.json)).

**What it does not say.** It does not bound closures that paid names outward (the referee's table has single values at
two inside births with two names paid out), nor how many births above four a narrowing can need.

**Status.** A proof resting on the exhaustive finite search of the SELF-ORGANIZE referee and on L1; the advisor's sharper
"four places" argument from the referee engine's table structure is not written here.
