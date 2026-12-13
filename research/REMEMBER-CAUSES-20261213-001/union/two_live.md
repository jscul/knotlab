# Two live causes can increase the count that works for one

**Counterexample to extending the count unchanged.** In one reachable part carrying one current cause, permit keeping two actual alternatives for a while, returning to at most one in each resulting part. With a uniform eligible first name and uniform legal partner, the expected final number of names still under observation can strictly **exceed** the initial number. Hence no nonnegative process with nonincreasing conditional mean can agree with the [old count](observe.md) at all one-cause cuts and cover all such policies, whatever value it uses at two causes. This compares counts. It does not prove survival or count how many future losses will need a particular cause.

## Many actual alternatives to keeping the first loss

Start from one eight-name knot. The first five payments of [the opening](../replay/both.md) give a separate mixed even six. Make the [one-list entrance](../../REBUILD-SPLITS-20261213-001/short/wide.md#one-terminal-before-the-cross) of width $2r$, then pay the tip cross $G$ on the two newest sixes $A,B$. This fixed loss separates the original opposite pair $P$. Follow only the larger part, protecting its receipt $D$. Within it take the first slots of each successive pair $R_{2j-1},R_{2j}$ of fours together to produce $Z_j$, for $j=1,\ldots,r$. These are legal crosses between ordinary mixed groups. Each leaves two ordinary mixed triples. The menu now has
$$
                   m=16+12r
$$
names. Its groups are two fives, the six $D$, the $2r$ triples and the $r$ sixes $Z_j$, all mixed with one combined parity. This is a finite specified history with positive probability.

Use **any** still available slot of $R_{2j}$ with **any** slot of $Z_k$ for $k<j$ at $e$. The two remaining names of $R_{2j}$ must now be opposite. A meeting of one of them with a surviving $B$ name disappears. The other $p=m+2$ names form a single complete menu with the two receipts, including the shortened ordinary five of $Z_k$. Every one of these $18\binom r2$ pairs admits a literal positive comparison.

Indeed, omit only $G$. Choose the effective suffix beyond $R_{2j}$ even by fitting the intact tip $A$. Keep every other remaining triple mixed. Later adjacent pairs lie wholly in this suffix. Each contributes a fixed sum from its issued six in both backward orientations. Neither input of $e$ changes that suffix, because $k<j$. Thus the entire $R_{2j}$ may even be constant. The shortened $Z_k$ and every other issued six can be kept mixed in every required completion. Put $P$ opposite and fit the total with the unmarked letters of $B$. Flipping the watched old letter of $R_{2j}$ and the $B$ mark together preserves that total, with $B$ mixed in both settings. The displayed words in the missing relation allow the watched pair. Before $e$ the same choice with a mixed $R_{2j}$ tail allows the meeting too. All retained payments exist and are legal, with exactly the same physical inputs. The same comparison for two adjacent pairs is checked [directly on names](../replay/two_live.md).

## Waiting while either can still be used

Let $r=512$, so $m=6160$, $p=6162$. At this point do not prescribe another draw. Take the next service of this menu. If $D$ is touched, lose the comparison. At any of the indicated qualifying payments $e$, leave its newly split opposite pair unmarked, keeping **both** $G$ and $e$ in the large part. At every other safe payment just keep $G$ on all resulting parts and stop. All decisions are functions of the observed history so far.

On taking both alternatives, wait $k=\lfloor p/100\rfloor=61$ services of the entire $p$-name family. Ignore no physical work. Carry each unexpired mark into every child, with no further updates to a newer loss. Then keep just one surviving mark everywhere if possible. This discards surplus marks on that global cut, including in descendants not served on the last draw. Only dropping marks needs no local service. A live mark here means receipt still unused and an actual verified line to that mark. There is no guarantee of another loss requiring it.

The probability to use a given untouched receipt at one such service is at most $12/p$, by the endpoint marginals. While both remain live they still share a menu of at least $p-12k$ names. Indeed all the original ordinary groups that no payment has touched remain ordinary, entering the predicate only through their combined parity. Every one of them can flip with any other using mixed assignments at a supported total. A service touches at most two original groups of at most six each. This proves the menu bound even if many other names separate. Thus the probability of touching both receipts at the same service is at most $72/[p(p-12k-1)]$. For different services condition on the earlier one and use the individual bound twice. The chance of losing both is at most
$$
 \delta=\frac{144 k(k-1)}{p^2}+\frac{72k}{p(p-12k-1)}<.016.
$$
Every service added four names. On this branch expected active size is at least $(1-\delta)(p+4k)>1.02p$. Combining the alternatives at the initial service, the expected size at the stop is greater than
$$
 (1-12/m)(m+4)+
 \frac{18\binom r2}{\binom m2}\,[1.02p-(m+4)] > m+7 .
$$
The [rational check](two_live.py) also verifies the next length. The local waits finish almost surely by [eventual service](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part). For a putative nonnegative decreasing price stop first at a bounded number of global payments and then take the limit inferior. It could not give this increase between two cuts priced at their active sizes.

The obstruction also applies to any price uniformly asymptotic to the active size on one-cause cuts as that size tends to infinity. As $r$ tends to infinity the chance of the indicated first payment tends to $1/8$. On that event the lower ratio for the terminal count tends to $1.04(1-.0144)>1$. On all other safe first draws the ratio tends to one, while first-draw expiry has vanishing probability. Every nonzero terminal size in the estimate diverges, so uniform relative errors tending to zero cannot absorb this gain. This only concerns prices subject to that normalization across all these histories.

**Limit.** The construction spends an already available supply of ordinary triples. The count gives no credit for rebuilding that supply, and the remaining marked parts can have no usable successor at all. Conversely, merely repricing the intermediate state with two marks cannot repair an estimate that must return to raw size. A new estimate would have to value the opportunities left even at a one-cause cut, or prove a different form of renewal. This is the unresolved distinction between an unused receipt and a future payment that will actually require its cause.

    prlimit --as=134217728 -- python3 -B research/REMEMBER-CAUSES-20261213-001/union/two_live.py
