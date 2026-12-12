# One local parity on five places suffices

**Claim.** Use the [two-input law](../instrument.md) with copies of a fixed primitive. Suppose that on fixing all but five letters of a copy, the allowed words are exactly the words of one parity on those five. Then for arbitrarily large $n$ there are legal histories of $3n/2$ knots such that **every missing word**, pinned on the currently available names, requires an ordinary resolution clause of width at least $n/1000$. Even on any later legal extension, every missing word still needs this width. With the same primitive and exactly as many knots there are legal histories of bounded proof width. The [converse](../blocks/proof.md) uses the same primitive test.

This argument uses the [earlier balanced-clause idea](../../../proofs/NATIVE-HARDNESS-20261024-001B/NATIVE-HARDNESS-20261024-001B-P001_only_parity_is_hard/proof.md) from the three-place problem. We give the proof here for arbitrary arity with the special requirement of legal two-input growth. The designated copies alone will be charged. This permits further growth anywhere, even at the designated names. The diagram used below is just the record of which knots share a physical name.

## The arrangement grows from one knot

Take $n$ divisible by eight, sufficiently large. Make a sequence of $n$ main knots, each after the first taking two names from its immediate predecessor. Take a perfect matching of these $n$ knots. For each matched pair add a further knot using one still-available name from each of them. Call these the additional knots. Their order is arbitrary. No main knot now has more than five shared names. The two end knots have three. Every additional knot has two. These are the only shared names. At every knot reserve the five positions of the proposed parity restriction in advance for the construction of the example. The shared names must use these positions. There is no need to write any value into a physical history. The values below are only to certify legality.

Pin the available names not among the five to the prescribed fixed word. Pin any unused ones among the five so that the remaining local relations require one parity each on their shared names. We may change the required parity at a two-input additional knot by reversing any one of its three unused letters among the five. Make the sum of all required parities odd. Every shared name would be counted twice, which makes this word impossible. Thus this final projection is constrained. By the [prefix argument](../blocks/proof.md) every prefix was legal. In particular no preselection of an impossible word is part of the growth law.

## A proof clause must mention many names

Consider any later stage, including the stage just built, and **any** missing word of that stage. In the direct encoding substitute the word on all available names. A physical name already shared in the displayed construction always remains shared and is never pinned. Every clause resulting from one local forbidden tuple refers only to its own knot. Every proper subset of the physical knots has a satisfying assignment with these pins, by the fixed-list omission property. This is stronger than requiring that an individual clause can be removed.

For a clause $C$ let $\mu(C)$ be the least number of main knots in a collection of physical knots implying $C$. Other knots, no matter how many, cost zero. The empty clause has cost $n$. Each initial clause has cost at most one. Weakening does not raise the cost and resolution gives a cost at most the sum of the costs of its premises. Work back from the empty clause through a premise of larger cost until the cost is below $2n/3$. It must still be at least $n/3$. Call the resulting clause $C$.

Choose a minimizing collection for $C$ and, among those, one of least total cardinality. Let $S$ be its main knots. Every shared name between the collection and its complement must occur in $C$. Otherwise remove the incident knot on the inside. There is an assignment satisfying the remainder and falsifying $C$, by the second minimization even when the removed knot has cost zero. It violates the removed knot. Flipping just that shared name repairs the knot by K2, preserves the pins, and preserves every other constraint in the collection. It leaves $C$ false, impossible.

Consequently every consecutive change of membership in $S$ along the main sequence costs two literals. Each matched pair with one member in $S$ and one outside costs at least one more literal, since its additional knot lies on exactly one side. These costs concern distinct names. In particular they remain valid after later births, without asking for any particular extension of the earlier impossible word.

## Existence of a suitable matching

Give all perfect matchings of the $n$ positions equal weight for this existence proof only. For a fixed $S$ of size between $n/3$ and $2n/3$, expose $n/8$ pairs successively by selecting a remaining member of $S$ and revealing its partner. There is always such a member since fewer than $n/4$ members have been consumed. The remaining available partners outside $S$ number at least $n/3-n/8>n/5$. Conditional on the earlier reveals each remaining partner has equal probability. For the number $X$ of crossings exposed, successive conditioning thus gives
$$\mathbb E[2^{-X}]\le(9/10)^{n/8}.$$
The chance of at most $n/1000$ crossings in the whole matching is at most $2^{n/1000}(9/10)^{n/8}$.

Only sets having at most $n/1000$ changes along the sequence need to be considered. The first membership bit and the positions of changes specify such a set. Their total count is bounded by
$$2\sum_{j\le n/1000}\binom{n-1}{j}\le 2\cdot1000^{n/1000}(1.001)^n.$$
The inequality follows by expanding the last factor. The product of the two bounds tends to zero, since
$$2000^{1/1000}(1.001)(9/10)^{1/8}<1.$$
Equivalently, raise to power 1000 and compare integers. Thus there is a matching for which every balanced $S$ needs the stated number of names, and the preceding argument forces linear proof width. No expansion theorem is needed. This selection proves existence, with no promise of linear width under the weighting of physical growth.

## Equal numbers of knots, equal numbers of available names

For the comparison just make $3n/2$ consecutive main knots by double uses and no extra meetings. Each uses at most four shared positions, so the same parity restriction with suitable pins proves legality by a total parity mismatch. After substituting **any** word, a contradiction can be proved in width at most four. Propagate the possible values of the two shared names at the end of each prefix. If a pair of values cannot occur, derive its excluding clause by resolving over the two incoming names. Explicitly, for each assignment to these incoming names either an earlier derived clause or an initial local clause excludes the four-letter combination. Weaken to its excluding clause if needed, then resolve twice by the two input positions. At the first and last knot omit the absent pair. The last exclusion is the empty clause.

In both histories with $h=3n/2$ physical knots the number of available names is $(r-4)h+4$. Each reading needs every physical knot. The comparison separates its width from the width of an ordinary resolution refutation of a missing word. It is not a lower bound for a method that may add parity equations.
