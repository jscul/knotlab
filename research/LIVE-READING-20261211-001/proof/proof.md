# Choosing a meeting after both inputs disappear

**Standard statement.** Start with one binary relation invariant under every permutation of its names and under exchanging both letters. Each birth identifies exactly two distinct names occurring once with two places of a fresh copy of that relation. All other places are fresh. On each proposed birth, forget every name that now occurs twice. Offer the birth precisely when the exact projection on the remaining names passes K1–K3.

**Nearest known result.** In [growth with not-all-equal knots](../../WORD-GROWTH-20261211-001/controls.md), a meeting can leave a binding that keeps one spent input. Forgetting both frees the available names after the first meeting. The present [law](../instrument.md) changes the primitive and tests the available names alone. The proofs below use the stated relations directly.

**Result.** Six is the least arity in this symmetric binary comparison that increases the width at every meeting and can offer one pair while refusing another. The successful primitive forbids weights two and four. In every maximal order one binding determines each offer and makes the next binding, gaining two names each time. Every physical knot is essential to each resulting fixed reading. One order uses every name eventually while repeatedly choosing a pair indistinguishable from a refused one in arbitrarily large nearby views, even at equal separation. Another order also uses every name eventually and never has a refusal.

## The test before the meeting

A word's weight is its number of ones. For a current available-name relation write $H$ for its missing words. K2 says exactly that $H$ contains no two words differing at just one name. For two chosen names $x,y$, fix all other letters. The missing assignments to $x,y$ form an independent subset of $\{00,01,10,11\}$ under single-letter changes. Such a subset has at most two elements. A two-element subset is either $\{00,11\}$ or $\{01,10\}$.

The new physical knot has four fresh names. Fix their word of weight $t$. Its missing assignments to the two shared inputs are

| $t$ | Missing input assignments |
|---|---|
| 0 | $11$ |
| 1 or 3 | $01,10$ |
| 2 | $00,11$ |
| 4 | $00$ |

A proposed new boundary word fails to extend precisely when the old and new missing assignments together cover all four shared assignments. Thus the two missing sets must be the two complementary pairs in the table. In particular **offer $x,y$ exactly when some current missing word is still missing after flipping both $x$ and $y$**. The two missing words agree everywhere else. The test uses the current relation alone.

This also gives the exact next missing words. For each fixed old remainder, an old missing pair $00,11$ allows every fresh word of weight one or three in the *new missing set*. An old missing pair $01,10$ allows every fresh word of weight two there. Every other old remainder admits all fresh words in the new allowed relation. Physical witnesses for the old relation have already been quantified out. The new knot mentions just its two available inputs from the old record. Any satisfying shared assignment can therefore be lifted to an actual satisfying old physical word and joined to the specified new knot. This proves exact inheritance from one binding at every step, including in a record with other earlier meetings.

At the seed all missing words have even weight. If current missing words have parity $h$, and an old remainder has parity $s$, a missing pair of shared assignments has parity $h+s$ modulo two. The fresh word in a new missing word must have the opposite parity. Every new missing word therefore has parity $1+h$. This proves K2 after every trial. When the test succeeds there is a missing word, giving K1, and the all-zero physical word gives K3. When it fails the entire next list is free.

After each successful birth some fixed old remainder admits either the whole weight-two class or the whole weight-one-or-three class on the newest quartet in the missing set. For any two members of that quartet choose one zero and one one, and fill the other two to achieve an admitted weight. Exchanging the chosen letters preserves that weight. Every pair in the newest quartet is therefore offered. The seed also admits a meeting. There is no finite maximal order. With $m$ physical knots the width is $6+2(m-1)$. K2 makes every proper projection of this available list full. Even knowing all its proper projections gives the same answer on every pair. The two-word test is a smaller certificate of an offer, but both words specify the entire list.

## Which smaller and competing primitives survive?

Under the name symmetry, the missing words are specified by a set of weights $F\subseteq\{0,\ldots,r\}$. Letter symmetry requires $F=r-F$. The primitive passes K1–K3 exactly when $F$ is nonempty and contains no consecutive weights. For a first meeting of two copies to leave a missing word, one copy must exclude both $01,10$ at fixed other letters, and one must exclude both $00,11$. This requires an interior weight in $F$ and two weights in $F$ differing by two. These conditions also suffice, since the two remainders may be chosen independently. A birth changes width by $r-4$.

| Arity | Missing weights for primitives unable to make the first meeting | Other primitives |
|---|---|---|
| 3 | $\{0,3\}$ | None |
| 4 | $\{0,4\}$, $\{2\}$ | $\{0,2,4\}$, $\{1,3\}$ give parity |
| 5 | $\{0,5\}$, $\{1,4\}$ | None |
| 6 | $\{0,6\}$, $\{1,5\}$, $\{3\}$, $\{0,3,6\}$ | $\{0,2,4,6\}$, $\{1,3,5\}$ give parity. $\{2,4\}$ gives the present rule |

The table exhausts the complement-paired weight sets with no consecutive weights. Below three names there are too few places for two loops and a contact, or for a width gain. For either parity primitive in the table the exact boundary is one parity equation on every available name. Adding a copy cancels the two shared letters when its equation is added to the old one. The resulting equation is sufficient since either shared input can be chosen to complete their required parity. Every pair is offered. The six-name result distinguishes pairs without putting different roles on the physical places.

## Physical omissions and infinite continuations

Hold the measured available list fixed when omitting a physical knot. A name that loses its only occurrence in this test is free. At the seed an omission gives every word. Inductively, omitting an earlier knot frees the old available list. For any assignment to the new survivors pick shared letters accepted by the new physical knot with the specified fresh word. Such letters always exist, for instance by making its weight odd. The old remainder and these two letters now extend. Omitting the newest knot instead leaves a proper projection of the old binding and four free fresh names. Hence **each single omission frees the entire fixed list**. A refused trial already has full projection, which persists under every omission. Also, at an accepted trial, splitting either one of the shared identities into two independent, still hidden copies frees the fixed resulting list. One can choose the other shared letter freely and use K2 on both sides to fill the separated copies.

On the full physical names the condition is precisely that each written six-name word has odd weight or is constant. With two or more knots the full physical relation has constrained proper projections, including any physical knot's six names. The single wider binding is its indicated projection. Every satisfying physical assignment extends across every subsequent birth by choosing fresh letters of suitable parity. Successive extensions give a solution on any specified infinite continuation. Thus the exact reading of each finite stage survives as a projection of that infinite relation, even after its names have been spent. The same extension works after any one old physical omission if the later knots are kept fixed. At the common all-zero solution changing any one physical name alone leaves only weights zero and one at its incident knots. Every name has a finite-change source in every order.

The names that remain usable forever have full joint projection. Each finite selection of them lies properly in some later, larger available list and is therefore free. To extend a simultaneous prescription on an infinite set of such names, consider the finite physical assignments through stage $n$ honoring the prescribed letters that have appeared by then. This family is nonempty at every $n$ by the finite-selection argument. Restricting an assignment to an earlier stage stays in its family. There are finitely many choices at each level, so among the children of any assignment with arbitrarily distant descendants there is another with arbitrarily distant descendants. Successive choices from the empty assignment give a single solution. In the orders below where every name is eventually spent, the ultimate available set is empty. The increasing sequence of finite-stage bindings makes a different assertion.

## The first refusal

Write $M_k$ for the mixed words on $k$ names, excluding the two constant words. Write $E$ for all words of weight two on a quartet and $O$ for all words of weights one or three on a quartet. These descriptions below always refer to *missing* words. Different groups are disjoint. No group designation is used by the physical rule.

After the first meeting let $A,B$ be the two remaining quartets. The table for the two hidden inputs gives exactly

$$
J(A,B)=(E(A)\times O(B))\ \cup\ (O(A)\times E(B)).
$$

There are $2\cdot6\cdot8=96$ missing words. Consume one name from each quartet. Both assignments in an old missing pair have to leave $A$ and $B$ mixed. This happens precisely when the three remaining letters in each are mixed. Their completion parities then decide which two shared assignments are missing. With the fresh quartet $C$ the new missing set comprises mixed words on $A_3,B_3,C_4$ of even total parity, by the two-input table. It has $2\cdot3^2(6+8)=252$ words. Consume a second name from each of the same two original quartets. Now the two old residual pairs must both be mixed for the same reason. Their parities cancel. With the fresh quartet $D$ the result is exactly

$$
P(A_2)\times P(B_2)\times J(C,D),\qquad P=\{01,10\}.
$$

This gives $2^2\cdot96=384$ missing words. A name from $A_2$ and one from $B_2$ cannot be flipped together in any missing word, since each has a fixed opposite mate when the other letters are held. They are refused. A name from $C$ and one from $D$ are offered. An assignment of weight two on a quartet can be taken to one of odd weight by flipping its chosen letter, and this can be done in reverse on the other quartet.

Four physical knots are the earliest possible refusal. At the seed every pair is interchangeable. In $J$ all within-quartet pairs can exchange opposite letters, and the preceding change of parity covers the cross pairs. At three knots there are only two shapes up to name permutation. The cross shape is the mixed $3,3,4$ description above. For two names in one group choose opposite letters there. For one name in each of two groups set the other letters in each of those groups mixed. In either case flipping the two preserves mixedness and total parity, and a remaining group can set either parity to complete the word. The other shape consumes two from the same quartet of $J$ and is the one-exception family described next, in which again all pairs are offered.

## Repeating the choice

Call a pair ordinary at weight one and exceptional at weight zero or two. Call a quartet ordinary at weight two and exceptional at weight one or three. These words describe which missing assignments are present. A family with exactly one exceptional group allows *all* choices of its position and all words of the indicated weights. In particular $J$ has this description on two quartets.

When two names of a single quartet are used, its remaining pair and the next quartet replace it. The exact two-input table gives

| Old quartet in the missing words | Remaining pair | New quartet |
|---|---|---|
| Ordinary | Ordinary | Ordinary |
| Exceptional | Exceptional | Ordinary |
| Exceptional | Ordinary | Exceptional |

Indeed an old weight-two word has both completions only for a mixed remaining pair and the shared assignments $01,10$. For an old quartet of odd weight, an equal remaining pair admits $01,10$, and a mixed remaining pair admits $00,11$. When a whole two-name group is used, an ordinary pair yields an ordinary new quartet, and an exceptional pair yields an exceptional new quartet. Every entry permits all the displayed choices. Other fixed groups are carried through. It follows that using two names within a group preserves a family with exactly one exceptional group. This proves the third-knot assertion above.

In such a family with at least two groups **every pair of names is offered**. Within a group put the exception elsewhere and exchange opposite letters of an ordinary word. Across two groups choose their words so one letter change in each transfers the exception from one to the other. Every ordinary pair or quartet can be changed to an exceptional word by flipping its specified letter. In reverse choose that word first and undo the flip. Thus there is even an order using every name eventually with no refusals. Starting with $J$, process all quartets present at the beginning of a round. Use two names in each, then its remaining two. This replaces each original quartet by two new ones and preserves the one-exception description at every intermediate stage. Repeat on the new quartets. The chosen meetings in this order are within their respective makers.

For the order with recurring refusals, start from $P(A_2)P(B_2)J(C,D)$ above. Maintain a coupled pair $J(C,D)$ and a nonempty finite family of independent ordinary groups. Here independence is the Cartesian product of the specified *missing* sets. Each ordinary group has fixed parity. Using a pair within one factor leaves every other factor unchanged, by the exact table. Trying one name in an independent ordinary group and one outside never works, since changing that one letter leaves its factor.

At the beginning of each round spend all names of the ordinary groups then present. An ordinary pair yields a fresh ordinary quartet. For an ordinary quartet, use two of its names, then its remaining ordinary pair. This gives two fresh ordinary quartets. Pick one of the resulting quartets and call it $X$. The coupled part is still $J(C,D)$.

Prolong $D$ by repeatedly spending two names of its newest quartet and using the new quartet for the next step. Its end quartet is $Z$. The active missing words have exactly one exceptional group among $C$, the residual pairs of this sequence, and $Z$, by the table. Independently prolong $X$ the same way, ending with quartet $Y$. All residual pairs there and $Y$ remain ordinary. A name $c$ in $C$ can now meet a name $z$ in $Z$, since these groups can exchange the exception. The same $c$ cannot meet a name $y$ in $Y$.

Actually use $c,z$. A pair of missing words witnessing this offer must exchange the exception between $C$ and $Z$. If some other group were exceptional, both endpoint quartets would be ordinary, and changing one letter in each could not keep them ordinary. Thus every residual pair of the prolonged active sequence is now forced ordinary. For each such ordinary assignment the surviving endpoint calculation is *exactly* the first cross use in $J(C,Z)$ above. Use a second name from each of $C,Z$. The second cross gives two independent ordinary residual pairs and a fresh $J$ on the two new quartets. The unused independent ordinary groups, including $Y$, carry through. This is the initial condition for another round, including its nonempty supply of ordinary groups. The two actual cross uses involve different making knots.

Every round is finite. All pre-existing ordinary groups are fully serviced at its start. Residues made during the round become ordinary by its end and are serviced in the next. The two fresh active quartets of each round are used in the next, with any still unused names becoming ordinary and then spent. This accounts for every physical name, for any finite prolongation lengths chosen at the successive rounds. The construction selects a witness order among the offered moves. No part of its bookkeeping is a condition of the law.

## Identical nearby views and physical interventions

Count a step between two distinct names occurring together in one knot. For the proof one may equally first count changes of knot across a shared name. Two available names with different makers at shortest such maker separation $d$ have exactly $d+1$ co-knotted steps between them. A shortest sequence of makers gives the upper bound. Conversely any sequence of name steps supplies successive witnessing makers beginning and ending at those unique makers, with at most one change per intermediate name.

In the preceding round consider the record just before prolonging $D$ and $X$. Let $d_D,d_X$ be the maker separations from the maker of $C$ to their makers. Each new knot of a prolongation attaches only to its predecessor through the two names consumed there. Consequently the maker separations to the new tips are exactly $d_D+L_D,d_X+L_X$ after lengths $L_D,L_X$. Choose these sums equal, with both lengths exceeding $2R+4$. The choices $\{c,z\}$ and $\{c,y\}$ are now equally separated in one and the same reached record. Around each terminal name the last $R$ co-knotted steps see the same sequence of knots, with the same available and twice-used names and the same two shared identities at each change of knot. The sequence beginnings are outside these views. The neighborhood of $c$ is literally the same for both tests and is disjoint and nonadjacent to the terminal neighborhoods. Matching the terminal names and their corresponding unnamed knots therefore gives an isomorphism of the two radius-$R$ views fixing $c$ and matching its proposed partner. This holds even if one keeps the individual physical knots and name availability in those views.

Take the radii successively $1,2,3,\ldots$ in the single order just constructed. Each indistinguishable accepted pair is actually used, every name is eventually used, and any fixed radius fails arbitrarily far along that order. This excludes a decision based on a fixed nearby view, even with the tested separation. It makes no lower bound claim for arbitrary global computations, stored summaries, or queries on whole words.

Deleting a physical knot and recomputing availability can have different effects from omitting it at a fixed observed list. In the four-knot two-cross example, delete the last cross knot and retain a tested name from each of $A_2,B_2$. The remaining three knots are the cross shape with all pairs offered. This turns the refusal into an offer. A pair in $C$ was offered and remains so. For the converse, make a three-knot sequence, always using two names of the newest knot, and test two surviving seed names. They are offered in the one-exception family. Delete the middle knot. The seed and the last knot are now disjoint. A trial using those two seed names leaves the last primitive as a constrained proper projection, violating K2 on the recomputed available list. The same intervention works with different makers in a five-knot sequence of this kind. Test surviving names of the first and third knots and delete the fourth. The fifth then supplies the separate constrained projection. The every-omission theorem concerns physical necessity for the exact observed words. These examples show why it cannot be substituted for necessity to each individual menu entry.

The retained inputs to the construction are the physical six-name law, one seed, two-use availability, two consumed inputs and four fresh names at every birth, and the reading of all currently available words. The primitive, growth law and observation are supplied. The proof establishes selective unbounded growth and a limit on nearby decisions under these assumptions. No weighting or stronger foundational conclusion enters the argument.
