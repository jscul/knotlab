# A fixed symmetric law with every pair eligible

One payment suffices for a known-law obstruction. Take a symmetric binary rule of arity $q+2$, $q\ge5$, with missing weights $F=\{0,2,q,q+2\}$. It is invariant under every permutation of the names and under global complementation. Even $q$ gives the primary even-arity comparison. The two checked cases are $q=6,8$. At the opening just after its first payment, every one of the $\binom{2q}{2}$ pairs can pay. Every permutation preserves the entire named $S,I$ observation. Some of those permutations change both the exchange loss and the raw disagreement count of a chosen eligible pair. They can take a payment after which growth stops to one after which another payment is certain.

The earlier arity analysis already describes the two groups and the stopping alternatives at $q=5,6$. The feature needed here is what *all* common-setting interference bits record at the all-eligible opening. [Earlier growth analysis](../../WHY-EIGHT-20261215-001/arity/proof.md#the-only-seven-name-law-that-can-start) · [Fixed observations](../design.md)

## One exceptional letter

At a two-input join the new copy and the old table must between them exclude all four assignments of the two hidden inputs to leave a joint exterior word missing. No two missing words of the old relation differ at one letter, initially because the missing weights are nonconsecutive. This property survives a legal join by the two-input projection argument. At fresh weight $t$, a missing old **equal** pair $00,11$ can give a missing exterior exactly when the new copy excludes both opposite inputs, or $t+1\in F$. A missing old **opposite** pair $01,10$ works exactly when $t,t+2\in F$. Here these two fresh-weight sets are respectively $\{1,q-1\}$ and $\{0,q\}$. Both are nonempty. Thus all supported pair flips in this family really are eligible for the next copy. [Two-input calculation](../../WHY-EIGHT-20261215-001/arity/proof.md#two-places-seen-from-the-rest-of-a-word)

After the first payment, let $A$ be the $q$ remaining seed names and $B$ the $q$ new names. An old equal pair is missing precisely at remaining weight $0$ or $q$. An old opposite pair is missing at remaining weight $1$ or $q-1$. It follows that one group is constant, the other has one departure from a constant, and all such words occur. Equivalently, choose independently the two letters on $A,B$, then change exactly one of the $2q$ positions. The four constant backgrounds have pairwise differences on at least $q$ positions. The background and the exceptional position $i$ are unique, and there are $Z=8q$ distinct missing words. This description is a calculation from one legal history. No grouping or past identifier is an input to the qualitative decoder.

For a missing word with exceptional position $i$, reversing the two positions of a pair $p$ works exactly when $i\in p$. If so the exception moves to the other position. Otherwise the resulting word differs from this same background at three positions. It differs from every other background at at least $q-3\ge2$ positions. It is therefore outside the missing set. This establishes all the observations at once:

* $S(p)$ holds for every pair $p$. Taking the all-zero background already gives the two opposite missing completions for each pair, with an allowed next payment at fresh weight zero.
* $I(p,t)$ is false for two disjoint pairs. There is no exceptional position that belongs to both.
* $I(p,t)$ is true for every two distinct overlapping pairs. Put the exception at the common position. Either change separately moves it. The combined reversal acts at the two nonshared positions and no longer gives a missing word.

The answer depends only on whether queried positions coincide. Swap one name of $A$ with one of $B$, leaving all other names fixed. This one bijection preserves every bit simultaneously. It carries a chosen pair inside $A$ to one between $A$ and $B$.

## The two different prices

Within one group a literal swap preserves the missing set, so $d=0$. Its two letters differ precisely when the exception is at one of them, giving eight such missing words. For a pair between groups there are two backgrounds on which its original unexceptional letters agree, and two on which they differ. In total the two letters differ in $4q$ missing words. A literal swap loses its word exactly on a background with different letters and an exception away from the two tested names. There are $2(2q-2)$ such words. Therefore

| Chosen pair | Allowed disagreement count $C$ | Missing-word exchange loss $d$ |
| --- | ---: | ---: |
| Same group | $2^{2q-1}-8$ | $0$ |
| Different groups | $2^{2q-1}-4q$ | $(q-1)/(2q)$ |

At arity eight these counts are $2040,2024$ and the positive loss is $5/12$. At arity ten they are $32760,32736$ and the positive loss is $7/16$. The raw $C$ array, if given separately, identifies the division into the two groups for this example. This comparison does not disprove reconstruction after adding $C$.

## Actual successors of the matched payments

After a payment within one group a pair of missing completions requires the exception to be at a payer. The payers on those two completions are opposite. The surviving old names consist of two independently constant groups of sizes $q-2,q$, and the new $q$ are independently constant by the fresh-weight test. There are eight missing words. Every group has at least three names, so no further two-position reversal works.

For a payment between the groups both old remainders are constant, of size $q-1$ each. Write their letters as $a,b$. The two old payer completions are $(1-a,b)$ and $(a,1-b)$. Equal background letters $a=b$ require a constant new issue. If $a\ne b$ the new issue has exactly one exception. The successor has $4(q+1)$ missing words. The only possible further pairs are internal to that new issue since neither old remainder can change at only one or two places. Every pair in that issue can pay by moving its single exception with opposite completions. That further payment leaves only constant groups, so this example has finite continuations.

With the chosen payment fixed, the event that a further payment occurs and uses two of its newly issued names has probability zero within a group and one between groups. On the latter side the standard uniform eligible-name, uniform-partner weighting includes all $\binom q2$ pairs of the new issue, each with price $1/\binom q2$. The stopped branch has no probability conditional on a further payment. These are different consequences of two **marked** payments. Both marks were in the same reached opening, which has only one law for an unmarked random future.

## Exact checks and bounded comparison of different histories

The direct checker uses the canonical primitive test and then existentially tries all four hidden assignments in the first join. It compares every resulting missing word to the one-exception description. It evaluates $S,I,d,C$ on the actual named words, and tries every unordered pair against the actual next rule. It repeats the latter test after each of the two marked payments. The arity-eight pilot took 0.29 seconds. The full two-arity check was budgeted at seconds under 256 MiB and took 6.54 seconds with 16,636 KiB resident memory. [Direct checker](literal.py) · [Exact results](results.json)

| Arity | Eligible pairs | All two-pair queries | Positive interference bits | Next pairs after within / between |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 66 | 2,145 | 660 | 0 / 15 |
| 10 | 120 | 7,140 | 1,680 | 0 / 28 |

The prospective first tests were the two eight-name central laws with missing weights $\{3,5\}$ and $\{0,3,5,8\}$. Through three payments the search found no single qualitative-data matching changing a named $d$ or $C$ there. Each had $1,1,2,6$ distinct anonymous relations at ranks zero through three. They have the same two-input sections and agree after the first payment, as previously proved. The two-payment pilot for one law took 0.02 seconds, and the full two-law three-payment check took 0.87 seconds with 15,224 KiB. The lower-depth probe through other even arities stopped at the arity-ten witness in 0.11 seconds. [Measured-table search](search.py) · [Prior section identity](../../WHY-EIGHT-20261215-001/arity/proof.md#why-the-central-rules-have-just-one-family-with-that-capacity)

Separately, compare **different anonymous relations** at each fixed law and rank through three. All 43 nonempty, complement-invariant, nonconsecutive missing-weight sets at even arities $4,6,8,10$ were checked. At ranks $0,1,2,3$ the sums over the 43 separate laws of their counts of distinct anonymous reached relations were $43,22,36,78$. No two distinct anonymous relations at the same law and rank had isomorphic $S,I$ on this range. This gives no such negative result beyond three payments. [Cross-history checker](cross_check.py) · [Per-law coverage](cross.json)

Here is why the enumeration can make that bounded statement. A state stores every permitted tuple of the numbers of ones in the surviving supplier groups **in its missing set**. Every assignment of a given tuple has the same membership. Each surviving unordered pair of supplier types is tested, including using the same supplier twice when possible. Each update enumerates the remaining weights and all four old completions. To evaluate a qualitative query the search fixes the up-to-four named bits. Bit sets indexed by the weights on the unmarked names are intersected for the required rows and excluded for the failed fourth row. Raw numerical counts multiply each unmarked weight choice by its binomial multiplicities. This treats the exterior as one common setting for the changes.

For a fixed relation, the zero-$d$ transposition classes are exactly its fully interchangeable names. Quotient by them, then try every permutation of same-sized classes, comparing **all** weight rows. This gives a canonical code for an anonymous relation. Deduplicating these relations before the next payments is valid by covariance of the join. Independently, the search tests a transposition of two individual names against every $S,I$ query, grouping only names whose exchange preserves all returned bits. Patterns involving at most four actual names suffice with their original multiplicities. Transposition symmetries form equivalence classes and generate all permutations inside a class. Trying every permutation of whole classes of equal size and comparing every legal two-, three- and four-name query therefore tests exactly for a single simultaneous isomorphism. The relation code is used for deduplication and for checking whether a measured collision describes genuinely different relations. It is not part of the observation. A one-law pilot took 0.16 seconds. The full check was projected at seconds to tens of seconds under 256 MiB and took 4.87 seconds with 15,944 KiB.

For arity at least six the number of living names gives the rank once the arity is fixed. At arity four it does not. As a no-clock control, when the native rule allows only odd words, its joins alternate between allowed odd and allowed even parity on four names. Cancellation of the two paid bits gives this alternation directly. The different signs have identical $S,I,d,C$ and identical eligible menus. Consequently the equal-rank census above does not imply an all-age inverse at arity four.

~~~sh
prlimit --as=268435456 python3 -B research/BEYOND-EIGHT-20261215-001/cases/literal.py
prlimit --as=268435456 python3 -B research/BEYOND-EIGHT-20261215-001/cases/search.py --depth 3 --count 2
prlimit --as=268435456 python3 -B research/BEYOND-EIGHT-20261215-001/cases/cross_check.py
~~~
